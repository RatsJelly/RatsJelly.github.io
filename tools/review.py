"""Reviewer access for the offline site (owner, 2026-12-04 07:00: "leave the offline site but have a
password entry that could unlock the full site so i can continue to have people review it").

While OFFLINE is True, every placeholder page also carries its full page, encrypted:
  - a fresh random AES-256-GCM key per page encrypts the full HTML;
  - that key is wrapped with the site's RSA-OAEP public key (tools/review_key.json "pub");
  - the matching private key is stored only encrypted with the reviewer password
    (PBKDF2-SHA256, 600,000 rounds -> AES-256-GCM), in tools/review_key.json "priv".
So the build needs no password (the daily About task can rebuild), and the password is never in the repo.
The browser asks for the password, unlocks the private key, unwraps the page key and shows the full page;
the unlocked private key is kept in sessionStorage until the browser tab session ends.

Set up or change the password:  REVIEW_PW='...' python3 -B tools/review.py
Turn it off: delete tools/review_key.json and rebuild.
"""
import base64, json, os, sys
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

HERE = os.path.dirname(os.path.abspath(__file__))
KEYFILE = os.path.join(HERE, "review_key.json")
ITER = 600000
b64 = lambda b: base64.b64encode(b).decode()

def load():
    try:
        with open(KEYFILE, encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        return None

def setup(password):
    priv = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    pkcs8 = priv.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    spki = priv.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    salt, iv = os.urandom(16), os.urandom(12)
    kek = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(password.encode())
    ct = AESGCM(kek).encrypt(iv, pkcs8, None)
    data = {"pub": b64(spki), "priv": {"salt": b64(salt), "iv": b64(iv), "iter": ITER, "ct": b64(ct)}}
    with open(KEYFILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("reviewer key written to tools/review_key.json")

def seal(html, keys):
    """Encrypt one full page; returns the JSON blob for the placeholder page."""
    pub = serialization.load_der_public_key(base64.b64decode(keys["pub"]))
    k, iv = os.urandom(32), os.urandom(12)
    ct = AESGCM(k).encrypt(iv, html.encode("utf-8"), None)
    w = pub.encrypt(k, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    return {"w": b64(w), "iv": b64(iv), "ct": b64(ct), "p": keys["priv"]}

FORM = """<form id="rvf" style="margin:34px auto 0;max-width:340px;text-align:left" autocomplete="off">
<label for="rvp" class="small muted" style="display:block;margin-bottom:6px">Reviewer access</label>
<div style="display:flex;gap:8px"><input id="rvp" type="password" placeholder="Password" style="flex:1;min-width:0;padding:10px 12px;border:1px solid var(--line);border-radius:10px;font:inherit">
<button class="btn" type="submit" id="rvb">Unlock</button></div>
<p id="rvm" class="small muted" style="margin:8px 0 0;min-height:1.2em" aria-live="polite"></p></form>"""

HEAD = "<script>try{if(sessionStorage.getItem('rvk'))document.documentElement.style.visibility='hidden'}catch(e){}</script>"

JS = r"""(()=>{const D=JSON.parse(document.getElementById('rvd').textContent),S=crypto.subtle;
const u=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),e=b=>btoa(String.fromCharCode(...new Uint8Array(b)));
const show=()=>{document.documentElement.style.visibility=''};
async function open(pk){const k=await S.importKey('pkcs8',pk,{name:'RSA-OAEP',hash:'SHA-256'},false,['decrypt']);
 const raw=await S.decrypt({name:'RSA-OAEP'},k,u(D.w));const ak=await S.importKey('raw',raw,'AES-GCM',false,['decrypt']);
 const h=new TextDecoder().decode(await S.decrypt({name:'AES-GCM',iv:u(D.iv)},ak,u(D.ct)));
 if(document.readyState!=='complete')await new Promise(r=>addEventListener('load',r,{once:true}));
 document.open();document.write(h);document.close()}
async function unlock(pw){const b=await S.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
 const kek=await S.deriveKey({name:'PBKDF2',salt:u(D.p.salt),iterations:D.p.iter,hash:'SHA-256'},b,{name:'AES-GCM',length:256},false,['decrypt']);
 return await S.decrypt({name:'AES-GCM',iv:u(D.p.iv)},kek,u(D.p.ct))}
let saved=null;try{saved=sessionStorage.getItem('rvk')}catch(x){}
if(saved){open(u(saved)).catch(()=>{try{sessionStorage.removeItem('rvk')}catch(x){}show()})}
const f=document.getElementById('rvf'),m=document.getElementById('rvm'),btn=document.getElementById('rvb');
f.addEventListener('submit',async ev=>{ev.preventDefault();const pw=document.getElementById('rvp').value;if(!pw)return;
 btn.disabled=true;m.textContent='Checking…';
 try{const pk=await unlock(pw);try{sessionStorage.setItem('rvk',e(pk))}catch(x){}await open(pk)}
 catch(x){m.textContent='That password didn’t work.';btn.disabled=false}})})();"""

if __name__ == "__main__":
    pw = os.environ.get("REVIEW_PW", "")
    if len(pw) < 8:
        sys.exit("Set REVIEW_PW to the reviewer password (8+ characters).")
    setup(pw)
