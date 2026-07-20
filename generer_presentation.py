# -*- coding: utf-8 -*-
"""Génère la présentation PowerPoint de synthèse (direction) à partir des résultats d'analyse."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

from data_pipeline import load_clean_dataset

BLEU = RGBColor(0x1F, 0x4E, 0x79)
BLEU_CLAIR = RGBColor(0x2C, 0x6E, 0x91)
GRIS = RGBColor(0x40, 0x40, 0x40)
BLANC = RGBColor(0xFF, 0xFF, 0xFF)
FOND_CLAIR = RGBColor(0xF4, 0xF7, 0xFA)

df = load_clean_dataset()

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def add_slide():
    return prs.slides.add_slide(BLANK)


def set_background(slide, color=BLANC):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = color


def add_textbox(slide, left, top, width, height, text, size=18, bold=False, italic=False,
                 color=GRIS, align=PP_ALIGN.LEFT, font="Calibri"):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font
    return box


def add_bullets(slide, left, top, width, height, items, size=15, color=GRIS):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.space_after = Pt(8)
    return box


def add_header_bar(slide, title_text, subtitle_text=None):
    set_background(slide, BLANC)
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), prs.slide_width, Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLEU
    bar.line.fill.background()
    tf = bar.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = BLANC
    p.font.name = "Calibri"
    tf.margin_left = Inches(0.4)
    if subtitle_text:
        add_textbox(slide, 0.4, 1.2, 12.5, 0.5, subtitle_text, size=14, italic=True, color=GRIS)


def add_picture_centered(slide, path, top, max_width=12.0, max_height=5.4):
    from PIL import Image
    with Image.open(path) as im:
        w, h = im.size
    ratio = w / h
    width = max_width
    height = width / ratio
    if height > max_height:
        height = max_height
        width = height * ratio
    left = (prs.slide_width / Emu(914400) - width) / 2
    slide.shapes.add_picture(path, Inches(left), Inches(top), width=Inches(width), height=Inches(height))


# ============================================================================
# SLIDE 1 — Page de titre
# ============================================================================
s = add_slide()
set_background(s, BLEU)
add_textbox(s, 1, 2.4, 11.3, 1.2, "Analyse Stratégique AfriMarket", size=40, bold=True, color=BLANC, align=PP_ALIGN.CENTER)
add_textbox(s, 1, 3.5, 11.3, 0.8, "Performance commerciale, marketing et clients — Juillet à Décembre 2025",
            size=18, italic=True, color=RGBColor(0xD8, 0xE6, 0xF0), align=PP_ALIGN.CENTER)
add_textbox(s, 1, 6.4, 11.3, 0.6, "Direction Générale — Présentation Data Analyst", size=14, color=RGBColor(0xB0, 0xC8, 0xDC), align=PP_ALIGN.CENTER)

# ============================================================================
# SLIDE 2 — Contexte & méthodologie
# ============================================================================
s = add_slide()
add_header_bar(s, "Contexte & Méthodologie")
add_bullets(s, 0.6, 1.5, 12.0, 4.5, [
    "AfriMarket : e-commerce panafricain (Électronique, Mode, Beauté, Maison), 8 villes d'Afrique francophone.",
    f"Période analysée : 6 mois d'activité ({df['date_commande'].min():%B %Y} – {df['date_commande'].max():%B %Y}).",
    "Jeu de données brut : 10 100 commandes, avec doublons, incohérences de catégories, villes mal "
    "orthographiées, remises et prix aberrants, quantités nulles.",
    f"Après nettoyage rigoureux (documenté dans le notebook) : {len(df):,} commandes exploitables.",
    "Marge brute estimée via des taux de marge sectoriels usuels (hypothèse documentée, aucun coût "
    "d'achat fourni).",
], size=17)

# ============================================================================
# SLIDE 3 — KPIs globaux
# ============================================================================
s = add_slide()
add_header_bar(s, "Performance Globale — 6 mois")

ca_total = df["chiffre_affaires"].sum()
profit_total = df["profit_net"].sum()
panier_moyen = df.loc[df["statut_commande"] != "Annulée", "chiffre_affaires"].mean()
taux_annulation = df["indicateur_annulation"].mean()
taux_retour = df["indicateur_retour"].mean()

kpis = [
    ("Chiffre d'affaires", f"{ca_total/1000:,.0f} K€"),
    ("Profit net estimé", f"{profit_total/1000:,.0f} K€"),
    ("Panier moyen", f"{panier_moyen:,.0f} €"),
    ("Taux d'annulation", f"{taux_annulation:.1%}"),
    ("Taux de retour", f"{taux_retour:.1%}"),
]
card_w, card_h, gap = 2.3, 1.7, 0.2
total_w = card_w * 5 + gap * 4
start_left = (13.333 - total_w) / 2
for i, (label, value) in enumerate(kpis):
    left = start_left + i * (card_w + gap)
    card = s.shapes.add_shape(1, Inches(left), Inches(1.8), Inches(card_w), Inches(card_h))
    card.fill.solid()
    card.fill.fore_color.rgb = FOND_CLAIR
    card.line.color.rgb = BLEU_CLAIR
    card.line.width = Pt(1)
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = value
    p1.font.size = Pt(22)
    p1.font.bold = True
    p1.font.color.rgb = BLEU
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = label
    p2.font.size = Pt(12)
    p2.font.color.rgb = GRIS

add_picture_centered(s, "outputs/fig_evolution_mensuelle.png", top=3.9, max_width=11.5, max_height=3.3)

# ============================================================================
# SLIDE 4 — Catégories
# ============================================================================
s = add_slide()
add_header_bar(s, "Analyse par Catégorie",
               "Quelle catégorie doit être priorisée ou optimisée ?")
add_picture_centered(s, "outputs/fig_categorie_overview.png", top=1.9, max_width=12.2, max_height=3.6)
add_bullets(s, 0.6, 5.6, 12.0, 1.6, [
    "Électronique = 73% du CA mais taux de retour le plus élevé (≈15%) → à optimiser en priorité.",
    "Beauté et Maison : faible taux de retour, bonne rentabilité → potentiel de croissance sous-exploité.",
], size=15)

# ============================================================================
# SLIDE 5 — Géographie
# ============================================================================
s = add_slide()
add_header_bar(s, "Analyse Géographique", "Où devons-nous investir davantage ?")
add_picture_centered(s, "outputs/fig_geo_overview.png", top=1.9, max_width=12.2, max_height=3.6)
add_bullets(s, 0.6, 5.6, 12.0, 1.6, [
    "Kinshasa : 1er marché (~30% du CA), profit le plus élevé, quasi aucune annulation → renforcer les investissements.",
    "Douala : taux d'annulation anormal (≈13% vs ~0% ailleurs) → investiguer la cause opérationnelle avant d'investir.",
], size=15)

# ============================================================================
# SLIDE 6 — Marketing
# ============================================================================
s = add_slide()
add_header_bar(s, "Analyse Marketing", "ROI = (Revenus − Coût marketing) / Coût marketing")
add_picture_centered(s, "outputs/fig_marketing_overview.png", top=1.9, max_width=12.2, max_height=3.6)
add_bullets(s, 0.6, 5.6, 12.0, 1.6, [
    "Email : ROI ≈224× (canal massivement sous-investi) → augmenter le budget.",
    "Influenceur : ROI et rétention les plus faibles → auditer/optimiser avant renouvellement.",
], size=15)

# ============================================================================
# SLIDE 7 — Clients
# ============================================================================
s = add_slide()
add_header_bar(s, "Analyse Clients", "Comment améliorer la rétention ?")
add_picture_centered(s, "outputs/fig_pareto_clients.png", top=1.7, max_width=5.6, max_height=4.4)
pic2_left = 6.6
from PIL import Image
with Image.open("outputs/fig_segmentation_clients.png") as im:
    w, h = im.size
ratio = w / h
width2 = 6.1
height2 = width2 / ratio
if height2 > 4.4:
    height2 = 4.4
    width2 = height2 * ratio
s.shapes.add_picture("outputs/fig_segmentation_clients.png", Inches(pic2_left), Inches(1.7),
                      width=Inches(width2), height=Inches(height2))
add_bullets(s, 0.6, 6.15, 12.0, 1.2, [
    "74% de clients récurrents ; 31,6% des clients génèrent 80% du CA ; segment Platine disproportionnellement stratégique.",
], size=14)

# ============================================================================
# SLIDE 8 — Recommandations
# ============================================================================
s = add_slide()
add_header_bar(s, "5 Recommandations Stratégiques")
recommandations = [
    "Réduire le taux de retour en Électronique (≈15%) — audit qualité fournisseur, fiches produit enrichies.",
    "Réallouer le budget marketing vers Email et Instagram Ads ; auditer/réduire Influenceur.",
    "Investiguer le taux d'annulation anormal à Douala (≈13%) avant d'y investir davantage.",
    "Concentrer les investissements de croissance sur Kinshasa et développer Beauté/Maison.",
    "Mettre en place un programme de fidélisation segmenté (Bronze / Argent / Or / Platine).",
]
top = 1.6
for i, rec in enumerate(recommandations, start=1):
    box = s.shapes.add_shape(1, Inches(0.6), Inches(top), Inches(0.6), Inches(0.9))
    box.fill.solid()
    box.fill.fore_color.rgb = BLEU
    box.line.fill.background()
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = str(i)
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = BLANC

    txt = add_textbox(s, 1.4, top, 11.2, 0.9, rec, size=15, color=GRIS)
    txt.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    top += 1.05

# ============================================================================
# SLIDE 9 — Conclusion
# ============================================================================
s = add_slide()
set_background(s, BLEU)
add_textbox(s, 1, 0.9, 11.3, 0.9, "Conclusion Business", size=30, bold=True, color=BLANC, align=PP_ALIGN.CENTER)
add_textbox(
    s, 1.2, 2.2, 10.9, 4.5,
    f"AfriMarket dispose d'un modèle rentable (profit net estimé ≈{profit_total/1000:,.0f} K€ sur 6 mois) mais "
    "concentré sur une catégorie à risque (Électronique : fort CA, fort taux de retour) et sur un canal "
    "marketing coûteux mais peu efficace (Influenceur). Les leviers de croissance rentable les plus immédiats "
    "sont la réduction des retours en Électronique, la réallocation du budget marketing vers les canaux à "
    "fort ROI, et la résolution du problème opérationnel de Douala. À moyen terme, la diversification vers "
    "Beauté/Maison et la fidélisation des meilleurs clients renforceront la résilience du chiffre d'affaires.",
    size=18, color=RGBColor(0xE8, 0xF0, 0xF7), align=PP_ALIGN.CENTER,
)

prs.save("Presentation_AfriMarket.pptx")
print("Présentation générée : Presentation_AfriMarket.pptx")
