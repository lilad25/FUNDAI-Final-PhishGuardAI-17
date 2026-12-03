from pathlib import Path
import json, joblib
import gradio as gr
from phishguard_core import build_demo
root=Path(__file__).resolve().parent
config=json.loads((root/'model_config.json').read_text())
model=joblib.load(root/'phishguard_model.joblib')
if __name__=='__main__':
    build_demo(model,config['threshold']).launch(theme=gr.themes.Soft(primary_hue='blue'),share=False,show_error=True)
