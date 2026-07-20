# -*- coding: utf-8 -*-
"""Génère le résumé exécutif (Word, 5 pages max) à partir des résultats d'analyse."""

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT

from data_pipeline import load_clean_dataset

BLEU = RGBColor(0x1F, 0x4E, 0x79)
GRIS = RGBColor(0x40, 0x40, 0x40)

df = load_clean_dataset()

doc = Document()

# Marges resserrées pour tenir en 5 pages
for section in doc.sections:
    section.top_margin = Cm(1.6)
    section.bottom_margin = Cm(1.6)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10.5)


def add_title(text, level=1, color=BLEU, size=16, space_before=6, space_after=4):
    h = doc.add_heading(level=level)
    h.paragraph_format.space_before = Pt(space_before)
    h.paragraph_format.space_after = Pt(space_after)
    run = h.add_run(text)
    run.font.color.rgb = color
    run.font.size = Pt(size)
    return h


def add_para(text, size=10.5, bold=False, italic=False, color=None, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color
    return p


def add_bullet(text, size=10.5):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.font.size = Pt(size)
    return p


def add_kpi_table(rows):
    table = doc.add_table(rows=1, cols=len(rows))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, (label, value) in enumerate(rows):
        cell = hdr[i]
        cell.text = ""
        p1 = cell.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p1.add_run(value)
        r1.bold = True
        r1.font.size = Pt(13)
        r1.font.color.rgb = BLEU
        p2 = cell.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run(label)
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = GRIS
    return table


# ============================================================================
# PAGE DE GARDE / EN-TETE
# ============================================================================
title = doc.add_heading(level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("Résumé Exécutif — Analyse Stratégique AfriMarket")
run.font.size = Pt(22)
run.font.color.rgb = BLEU

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("Performance commerciale, marketing et clients — Juillet à Décembre 2025")
r.italic = True
r.font.size = Pt(12)
r.font.color.rgb = GRIS
sub.paragraph_format.space_after = Pt(12)

# ============================================================================
# 1. CONTEXTE ET METHODOLOGIE
# ============================================================================
add_title("1. Contexte et méthodologie", size=14)
add_para(
    "AfriMarket est une entreprise e-commerce panafricaine (Électronique, Mode, Beauté, Maison) "
    "opérant dans 8 villes d'Afrique francophone. Cette analyse porte sur 6 mois d'activité "
    f"({df['date_commande'].min():%B %Y} – {df['date_commande'].max():%B %Y}) et répond à quatre "
    "constats de la direction : variations de CA, taux de retour préoccupant, dépenses marketing "
    "élevées, écarts de performance entre villes."
)
add_para(
    "Le jeu de données brut (10 100 commandes) contenait des doublons, des incohérences de "
    "catégories, des villes mal orthographiées, des remises et des prix aberrants, ainsi que des "
    "commandes à quantité nulle. Un nettoyage rigoureux a été appliqué (détail dans le notebook "
    f"joint), aboutissant à un jeu de données propre de {len(df):,} commandes exploitables. "
    "En l'absence de coûts d'achat fournis, la marge brute a été estimée à partir de taux de "
    "marge sectoriels usuels (hypothèse documentée, modifiable dans `data_pipeline.py`)."
)

# ============================================================================
# 2. PERFORMANCE GLOBALE
# ============================================================================
add_title("2. Performance globale", size=14)

ca_total = df["chiffre_affaires"].sum()
profit_total = df["profit_net"].sum()
panier_moyen = df.loc[df["statut_commande"] != "Annulée", "chiffre_affaires"].mean()
taux_annulation = df["indicateur_annulation"].mean()
taux_retour = df["indicateur_retour"].mean()

add_kpi_table([
    ("Chiffre d'affaires", f"{ca_total/1000:,.0f} K€"),
    ("Profit net estimé", f"{profit_total/1000:,.0f} K€"),
    ("Panier moyen", f"{panier_moyen:,.0f} €"),
    ("Taux d'annulation", f"{taux_annulation:.1%}"),
    ("Taux de retour", f"{taux_retour:.1%}"),
])
doc.add_paragraph().paragraph_format.space_after = Pt(2)

doc.add_picture("outputs/fig_evolution_mensuelle.png", width=Cm(16))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

# ============================================================================
# 3. INSIGHTS CLES
# ============================================================================
add_title("3. Insights clés", size=14)

add_title("3.1 Catégories", level=2, size=12, color=GRIS, space_before=4)
add_para(
    "Électronique génère ~73% du CA mais affiche le taux de retour le plus élevé (≈15%), "
    "contre 3 à 7% pour les autres catégories. Beauté et Maison sont les plus rentables "
    "relativement, avec un fort potentiel de croissance sous-exploité.",
    space_after=6,
)

add_title("3.2 Villes", level=2, size=12, color=GRIS, space_before=4)
add_para(
    "Kinshasa est le premier marché (~30% du CA, profit le plus élevé, quasi aucune annulation). "
    "Douala présente un taux d'annulation anormalement élevé (≈13% vs ~0% ailleurs), signal "
    "opérationnel à investiguer avant tout investissement supplémentaire.",
    space_after=6,
)

add_title("3.3 Marketing", level=2, size=12, color=GRIS, space_before=4)
add_para(
    "Email affiche un ROI exceptionnel (≈224×) pour un budget marginal — canal massivement "
    "sous-investi. Instagram Ads reste le principal moteur d'acquisition (CA le plus élevé, "
    "meilleure rétention à 80%). Influenceur cumule le ROI et la rétention les plus faibles.",
    space_after=6,
)

add_title("3.4 Clients", level=2, size=12, color=GRIS, space_before=4)
add_para(
    "74% des clients sont récurrents ; 31,6% des clients génèrent 80% du CA. Le segment Platine "
    "(top 25% par valeur vie client) est disproportionnellement stratégique et mérite un "
    "programme de fidélisation dédié.",
    space_after=6,
)

doc.add_picture("outputs/fig_categorie_overview.png", width=Cm(16))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_page_break()

doc.add_picture("outputs/fig_marketing_overview.png", width=Cm(16))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

# ============================================================================
# 4. RECOMMANDATIONS STRATEGIQUES
# ============================================================================
add_title("4. Cinq recommandations stratégiques", size=14)

recommandations = [
    ("Réduire le taux de retour en Électronique (≈15%)",
     "Cette catégorie pèse 73% du CA : audit qualité fournisseur, fiches produit enrichies "
     "(photos, dimensions, compatibilité) et contrôle qualité pré-expédition renforcé."),
    ("Réallouer le budget marketing vers Email et Instagram Ads",
     "Email (ROI ≈224×) est sous-exploité ; le canal Influenceur (ROI ≈21×, rétention la plus "
     "faible) doit être audité avant tout renouvellement de budget."),
    ("Investiguer le taux d'annulation anormal à Douala (≈13%)",
     "Identifier la cause opérationnelle (paiement à la livraison, délais, fiabilité logistique) "
     "avant d'augmenter les investissements dans cette ville."),
    ("Concentrer les investissements de croissance sur Kinshasa et développer Beauté/Maison",
     "Kinshasa est le marché le plus rentable et le plus sûr ; Beauté et Maison offrent un "
     "potentiel de CA sous-exploité avec un excellent taux de retour."),
    ("Mettre en place un programme de fidélisation segmenté (Bronze/Argent/Or/Platine)",
     "Programme VIP pour le segment Platine (25% des clients, valeur vie client ≈4 145 €) et "
     "campagne de réactivation ciblée sur le segment Bronze (achats uniques)."),
]

for i, (titre, detail) in enumerate(recommandations, start=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(f"{i}. {titre}")
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = BLEU
    add_para(detail, size=10, space_after=6)

# ============================================================================
# 5. CONCLUSION BUSINESS
# ============================================================================
add_title("5. Conclusion business orientée action", size=14)
add_para(
    f"AfriMarket dispose d'un modèle rentable (profit net estimé ≈{profit_total/1000:,.0f} K€ "
    "sur 6 mois) mais concentré sur une catégorie à risque (Électronique : fort CA, fort taux "
    "de retour) et sur un canal marketing coûteux mais peu efficace (Influenceur). Les leviers "
    "de croissance rentable les plus immédiats sont la réduction des retours en Électronique, "
    "la réallocation du budget marketing vers les canaux à fort ROI, et la résolution du "
    "problème opérationnel de Douala. À moyen terme, la diversification vers Beauté/Maison et "
    "la fidélisation des meilleurs clients renforceront la résilience du chiffre d'affaires face "
    "aux variations mensuelles observées.",
    space_after=4,
)

doc.save("Resume_Executif_AfriMarket.docx")
print("Document généré : Resume_Executif_AfriMarket.docx")
