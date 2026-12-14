from collections import Counter
from datetime import datetime
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak

NOMS = {
    'crack': 'Fissure', 'dent': 'Bosse / enfoncement',
    'missing-head': 'Tête de fixation manquante',
    'paint-peel-off': 'Peinture écaillée', 'scratch': 'Rayure',
}

def generer_rapport(image, annotee, detections, seuil, model_path):
    dossier = Path(__file__).parent / 'rapports'
    dossier.mkdir(exist_ok=True)
    date = datetime.now().astimezone()
    cible = dossier / f"inspection_{date:%Y%m%d_%H%M%S}_{uuid4().hex[:8]}.pdf"
    styles = getSampleStyleSheet()
    contenu = []
    def texte(value, style='BodyText'):
        contenu.append(Paragraph(escape(str(value)), styles[style]))
        contenu.append(Spacer(1, 8))
    def tableau(rows, widths):
        cells = [[Paragraph(escape(str(c)), styles['BodyText']) for c in row] for row in rows]
        t = Table(cells, colWidths=widths, repeatRows=1, hAlign='LEFT')
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#DCEAF4')),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('GRID', (0,0), (-1,-1), .4, colors.lightgrey),
            ('TOPPADDING', (0,0), (-1,-1), 7),
            ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ]))
        contenu.extend([t, Spacer(1, 12)])
    def photo(im):
        buffer = BytesIO()
        im.save(buffer, format='PNG')
        buffer.seek(0)
        w, h = im.size
        ratio = min(17*cm/w, 8*cm/h)
        contenu.extend([Image(buffer, width=w*ratio, height=h*ratio), Spacer(1,12)])

    texte('Rapport d’inspection visuelle', 'Title')
    texte(f'Date : {date:%d/%m/%Y %H:%M:%S %z}')
    texte(f'Modèle : {Path(model_path).name} | Résolution d’analyse : 1024 | Seuil : {seuil:.2f}')
    texte(f'Image : {image.width} x {image.height} pixels. Coordonnées depuis le coin supérieur gauche.')
    texte('Synthèse des prédictions', 'Heading2')
    texte(f'{len(detections)} défaut(s) prédit(s). Les scores expriment la confiance du modèle, pas une confirmation des défauts.')
    counts = Counter(d['classe'] for d in detections)
    tableau([['Catégorie', 'Nombre']] + [[v, counts[k]] for k,v in NOMS.items()], [13*cm,4*cm])
    texte('Image originale', 'Heading2')
    photo(image.convert('RGB'))
    contenu.append(PageBreak())
    texte('Image annotée', 'Heading1')
    photo(PILImage.fromarray(annotee))
    texte('Détail des détections', 'Heading2')
    if detections:
        rows = [['N°', 'Catégorie', 'Confiance', 'Rectangle (pixels) : x1, y1, x2, y2']]
        for i,d in enumerate(detections,1):
            rows.append([i, NOMS.get(d['classe'], d['classe']), f"{d['score']:.2f}", ', '.join(str(round(v)) for v in d['xyxy'])])
        tableau(rows, [1*cm,6*cm,2.5*cm,7.5*cm])
    else:
        texte('Aucun défaut détecté au seuil choisi. Cela ne garantit pas l’absence de défaut.')
    texte('Limites et vérification humaine', 'Heading2')
    texte('Ces résultats nécessitent une vérification humaine. Le modèle ne détermine ni la gravité, ni les dimensions physiques, ni les réparations nécessaires, ni l’aptitude au vol. Des défauts peuvent être manqués et des fausses détections peuvent apparaître.')
    texte('Référence expérimentale : sur le jeu de test de 40 images, mAP50 = 16,7 % et rappel moyen = 15,6 %. Ces valeurs décrivent ce jeu de test, pas la fiabilité de chaque prédiction sur cette image.')
    def pied(canvas, doc):
        canvas.setFont('Helvetica',8)
        canvas.drawRightString(19*cm, 1*cm, f'Page {doc.page}')
    SimpleDocTemplate(str(cible), rightMargin=2*cm, leftMargin=2*cm, topMargin=1.7*cm, bottomMargin=1.7*cm).build(contenu, onFirstPage=pied, onLaterPages=pied)
    return str(cible)
