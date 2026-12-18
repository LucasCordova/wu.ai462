"""Theme sample deck: one of every component. python3 build_sample.py preview -> preview.html"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tl_slides import *  # noqa: E402,F401

slides = [
    title_slide("What Is Production ML?", "Lecture W1T1: Course Overview", date="January 12, 2027"),
    outline(["Why models fail after launch", "The ML lifecycle", "How this course works"]),
    section("Why models fail after launch", "Training is the easy part"),
    light(h2("The notebook is not the product"),
          body(lst(["The data changes after you train", "The code around the model changes", "The world the model describes changes"]), y=160, h=210),
          body(box("failure", "FAILURE MODE", "Accuracy drops 12 points in a week, and nobody notices for a month."), y=400, h=110),
          body(box("production", "IN PRODUCTION", "Teams watch input distributions, not just accuracy, because labels arrive late."), y=530, h=110)),
    light(h2("Serving a model is a web service"),
          body(code('''from fastapi import FastAPI
import mlflow.pyfunc

app = FastAPI()
model = mlflow.pyfunc.load_model("models:/eta@champion")

@app.post("/predict")
def predict(ride: dict) -> dict:
    return {"minutes": float(model.predict([ride])[0])}'''), x=70, y=160, w=800, h=360),
          body(box("definition", "DEFINITION", "A <strong>model registry</strong> stores versioned models with a stage: `Staging`, `Production`, `Archived`.", frag=False), x=900, y=160, w=310, h=260)),
    light(h2("Three ways to serve"),
          body(table(["Pattern", "Latency", "Example"], [["Batch", "hours", "Nightly churn scores"], ["Real-time", "under 200 ms", "Fraud check at checkout"], ["Streaming", "seconds", "Ride ETA updates"]], hl={(1, 1)}), y=170, h=260),
          body(p("Status pills: " + pill("healthy", "green") + " " + pill("drift", "amber") + " " + pill("incident", "red") + " " + pill("v7", "violet")), y=470, h=60)),
    light(h2("Lab: break the model on purpose"),
          body(box("lab", "LAB", "<p style='margin:0'>In pairs: shift one input feature by 20% and watch what the drift report says. Which metric moves first?</p>", frag=False), x=70, y=170, w=640, h=200),
          timer(10, "Drift drill")),
    section("The ML lifecycle", "Data, train, registry, serve, monitor, repeat"),
]
write_deck(slides, HERE, "AI 462 theme sample")
