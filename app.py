from pathlib import Path
import gradio as gr
from ultralytics import YOLO
from rapport import generer_rapport

model = YOLO(str(Path(__file__).parent / "best.pt"))

def inspecter(image, seuil):
    if image is None:
        return None, "Choisis une image.", None

    result = model.predict(
        source=image,
        conf=seuil,
        imgsz=1024,
        device="cpu",
        verbose=False
    )[0]

    details = [
        f"{model.names[int(b.cls.item())]} : {b.conf.item():.2f}"
        for b in result.boxes
    ]

    bilan = "\n".join(details) if details else (
        "Aucun défaut détecté au seuil choisi. "
        "Cela ne garantit pas l’absence de défaut."
    )

    annotee = result.plot()[..., ::-1].copy()
    detections = [
        {"classe": model.names[int(b.cls.item())],
         "score": b.conf.item(), "xyxy": b.xyxy[0].cpu().tolist()}
        for b in result.boxes
    ]
    rapport = generer_rapport(
        image, annotee, detections, seuil,
        Path(__file__).parent / "best.pt"
    )
    return annotee, bilan, rapport

demo = gr.Interface(
    fn=inspecter,
    inputs=[
        gr.Image(type="pil", label="Image de l’avion"),
        gr.Slider(0.1, 0.9, value=0.25, label="Seuil de confiance")
    ],
    outputs=[
        gr.Image(label="Prédictions"),
        gr.Textbox(label="Détails"),
        gr.File(label="Télécharger le rapport PDF")
    ],
    title="Inspection des surfaces d’avions",
    description="Prototype pédagogique — prédictions à vérifier."
)

if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1",
        share=False,
        inbrowser=True
    )
