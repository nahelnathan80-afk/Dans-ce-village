import sys, torch, time
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts
import soundfile as sf
M="/home/user/models/xtts"
cfg=XttsConfig(); cfg.load_json(M+"/config.json")
m=Xtts.init_from_config(cfg); m.load_checkpoint(cfg, checkpoint_dir=M, eval=True)
torch.set_num_threads(4)
print(list(m.speaker_manager.speakers.keys()))
text="Dans mon village… chaque enfant a une étoile dans le ciel. Et cette nuit… la mienne s'est éteinte."
for spk in sys.argv[1:]:
    g,e=m.speaker_manager.speakers[spk]["gpt_cond_latent"], m.speaker_manager.speakers[spk]["speaker_embedding"]
    t=time.time()
    out=m.inference(text,"fr",g,e,temperature=0.7,speed=0.95)
    sf.write(f"xtts_{spk.replace(' ','_')}.wav", out["wav"], 24000); print(spk, time.time()-t)
