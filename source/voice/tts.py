import sys,os,time,json,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/claude/tts/whl/x'); os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
import types
for m in ('gradio','modelscope','funasr','datasets','spaces','torchcodec'): sys.modules.setdefault(m,types.ModuleType(m))
pk=types.ModuleType('voxcpm'); pk.__path__=['/home/claude/tts/whl/x/voxcpm']; sys.modules['voxcpm']=pk
import torch,numpy as np
torch.set_num_threads(int(os.environ.get('TH','2')))
from voxcpm.model import voxcpm2 as V
from safetensors.torch import load_file
P='/home/claude/tts/m/voxcpm2'
def load():
    t=time.time(); V.pick_runtime_dtype=lambda d,x:'bfloat16'
    cfg=V.VoxCPMConfig.model_validate_json(open(P+'/config.json').read()); tok=V.LlamaTokenizerFast.from_pretrained(P)
    cfg.max_length=1200
    vc=getattr(cfg,'audio_vae_config',None); vae=V.AudioVAEV2(config=vc) if vc else V.AudioVAEV2()
    ck=torch.load(P+'/audiovae.pth',map_location='cpu',weights_only=True); r=vae.load_state_dict(ck.get('state_dict',ck),strict=False)
    old=torch.nn.Module.register_parameter
    def reg(self,name,param):
        old(self,name,param)
        if param is not None and not getattr(self,'_real',0): self._parameters[name]=torch.nn.Parameter(param.to('meta'),requires_grad=False)
    torch.nn.Module.register_parameter=reg
    dt=torch.get_default_dtype(); torch.set_default_dtype(torch.float32)
    try: m=V.VoxCPM2Model(cfg,tok,vae,None,device='cpu')
    finally: torch.nn.Module.register_parameter=old; torch.set_default_dtype(dt)
    sd=load_file(P+'/model.safetensors'); miss=m.load_state_dict(sd,strict=False,assign=True)
    left=[k for k,p in m.named_parameters() if p.is_meta]
    for k,b in list(m.named_buffers()):
        if b.is_floating_point() and not k.startswith('audio_vae') and b.dtype==torch.float32 and 'cache' not in k and 'freq' not in k: pass
    import gc,ctypes; del ck; gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)
    print(f'load {time.time()-t:.0f}s unexpected {len(miss.unexpected_keys)} meta-left {left[:3]} vae {len(r.missing_keys)}/{len(r.unexpected_keys)}',flush=True)
    return m.eval()
def anon():
    return {l.split(':')[0]:int(l.split()[1])//1024 for l in open('/proc/self/status') if l.startswith(('RssAnon','RssFile'))}
M=None
@torch.inference_mode()
def say(text,desc='',ref=None,seed=1,cfg=2.0,steps=10,ref_text=None,maxr=6.0,maxlen=300):
    global M
    if M is None: M=load()
    torch.manual_seed(seed); np.random.seed(seed); c=None
    if ref and ref_text: c=M.build_prompt_cache(prompt_text=ref_text,prompt_wav_path=ref,reference_wav_path=ref)
    elif ref: c=M.build_prompt_cache(reference_wav_path=ref)
    t=time.time(); full=(f'({desc})' if desc else '')+text; y=None
    for w,_,_ in M._generate_with_prompt_cache(target_text=full,prompt_cache=c,min_len=2,max_len=maxlen,inference_timesteps=steps,cfg_value=cfg,retry_badcase=True,retry_badcase_max_times=2,retry_badcase_ratio_threshold=maxr): y=w.squeeze(0).float().numpy()
    return y,M.sample_rate,time.time()-t
