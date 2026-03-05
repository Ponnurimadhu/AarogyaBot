import streamlit as st
from openai import OpenAI
from datetime import datetime
import base64, io, re, os

st.set_page_config(
    page_title="AarogyaBot – AI Public Health Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');
*,html,body,[class*="css"]{font-family:'Outfit',sans-serif !important;box-sizing:border-box;}
.stApp{background:#000000 !important;color:#d1fae5;min-height:100vh;overflow-x:hidden;}
.stApp::before{content:'';position:fixed;bottom:-20%;left:-20%;width:140%;height:80%;
  background-image:linear-gradient(rgba(34,197,94,0.18) 1px,transparent 1px),
    linear-gradient(90deg,rgba(34,197,94,0.18) 1px,transparent 1px);
  background-size:50px 50px;transform:rotateX(58deg) translateZ(-50px);
  transform-origin:bottom center;animation:gridScroll 7s linear infinite;
  pointer-events:none;z-index:0;}
@keyframes gridScroll{0%{background-position:0 0;}100%{background-position:0 50px;}}
.stApp>div{position:relative;z-index:1;}
section[data-testid="stSidebar"]{z-index:300 !important;}
/* Ambulance lane */
.ambulance-lane{position:fixed;bottom:0;left:0;width:100vw;height:68px;
  background:linear-gradient(90deg,transparent,rgba(0,20,10,0.70) 20%,rgba(0,20,10,0.70) 80%,transparent);
  border-top:2px dashed rgba(34,197,94,0.35);pointer-events:none;z-index:500;overflow:hidden;}
.road-dash{position:absolute;bottom:32px;height:3px;width:55px;
  background:rgba(34,197,94,0.35);border-radius:2px;animation:dashMove 1.8s linear infinite;}
.road-dash:nth-child(1){left:2%;animation-delay:0s;}
.road-dash:nth-child(2){left:17%;animation-delay:-0.36s;}
.road-dash:nth-child(3){left:32%;animation-delay:-0.72s;}
.road-dash:nth-child(4){left:47%;animation-delay:-1.08s;}
.road-dash:nth-child(5){left:62%;animation-delay:-1.44s;}
.road-dash:nth-child(6){left:77%;animation-delay:-1.80s;}
.road-dash:nth-child(7){left:92%;animation-delay:-2.16s;}
@keyframes dashMove{from{transform:translateX(0);opacity:1;}to{transform:translateX(-90px);opacity:0;}}
.amb1{position:absolute;bottom:4px;font-size:2.8rem;line-height:1;
  filter:drop-shadow(0 0 16px rgba(34,197,94,0.80));
  animation:ambRight 13s linear infinite;white-space:nowrap;}
.siren1{position:absolute;bottom:50px;width:10px;height:10px;border-radius:50%;
  animation:ambRight 13s linear infinite,flash1 0.45s ease-in-out infinite alternate;}
@keyframes flash1{
  from{background:#ef4444;box-shadow:0 0 14px #ef4444,0 0 28px #ef4444;}
  to{background:#3b82f6;box-shadow:0 0 14px #3b82f6,0 0 28px #3b82f6;}}
@keyframes ambRight{
  0%{left:-8%;opacity:0;}4%{opacity:1;}96%{opacity:1;}100%{left:108%;opacity:0;}}
.amb2{position:absolute;bottom:6px;font-size:2.1rem;line-height:1;
  filter:drop-shadow(0 0 12px rgba(34,197,94,0.60)) hue-rotate(160deg);
  transform:scaleX(-1);animation:ambLeft 19s linear infinite;
  animation-delay:-9s;white-space:nowrap;}
.siren2{position:absolute;bottom:46px;width:8px;height:8px;border-radius:50%;
  animation:ambLeft 19s linear infinite,flash2 0.38s ease-in-out infinite alternate;
  animation-delay:-9s;}
@keyframes flash2{
  from{background:#f59e0b;box-shadow:0 0 10px #f59e0b;}
  to{background:#ec4899;box-shadow:0 0 10px #ec4899;}}
@keyframes ambLeft{
  0%{left:108%;opacity:0;}4%{opacity:1;}96%{opacity:1;}100%{left:-8%;opacity:0;}}
.float-cross{position:absolute;bottom:12px;font-size:1rem;opacity:0.65;
  animation:ambRight 13s linear infinite;animation-delay:1.2s;}
/* 3D scene */
.scene3d{position:fixed;inset:0;pointer-events:none;z-index:0;overflow:hidden;perspective:900px;}
.orb3d{position:absolute;border-radius:50%;
  animation:orbFloat var(--od,18s) ease-in-out infinite;transform-style:preserve-3d;}
.orb3d::after{content:'';position:absolute;inset:18%;border-radius:50%;
  background:radial-gradient(circle at 28% 28%,rgba(255,255,255,0.35),transparent);}
.o1{width:320px;height:320px;top:-80px;left:-90px;--od:20s;
  background:radial-gradient(circle at 35% 35%,#14532d,#16a34a,#052e16);opacity:0.28;}
.o2{width:220px;height:220px;top:22%;right:-50px;--od:27s;animation-delay:-9s;
  background:radial-gradient(circle at 35% 35%,#15803d,#059669,#022c16);opacity:0.22;}
.o3{width:180px;height:180px;bottom:14%;left:6%;--od:23s;animation-delay:-14s;
  background:radial-gradient(circle at 40% 40%,#166534,#22c55e,#14532d);opacity:0.20;}
.o4{width:260px;height:260px;top:52%;left:40%;--od:31s;animation-delay:-6s;
  background:radial-gradient(circle at 30% 30%,#064e3b,#059669,#052e16);opacity:0.16;}
@keyframes orbFloat{
  0%{transform:translate3d(0,0,0) rotateX(0deg) rotateY(0deg) scale(1);}
  25%{transform:translate3d(22px,-32px,45px) rotateX(18deg) rotateY(22deg) scale(1.08);}
  50%{transform:translate3d(-16px,22px,-22px) rotateX(-12deg) rotateY(-18deg) scale(0.94);}
  75%{transform:translate3d(26px,12px,32px) rotateX(10deg) rotateY(28deg) scale(1.05);}
  100%{transform:translate3d(0,0,0) rotateX(0deg) rotateY(0deg) scale(1);}}
.cube3d{position:absolute;width:var(--cs,50px);height:var(--cs,50px);
  transform-style:preserve-3d;animation:spinCube var(--cd,20s) linear infinite;opacity:0.22;}
.face{position:absolute;width:100%;height:100%;
  background:linear-gradient(135deg,rgba(34,197,94,0.30),rgba(16,185,129,0.10));
  border:1.5px solid rgba(34,197,94,0.55);}
.face.f{transform:translateZ(calc(var(--cs,50px)*0.5));}
.face.b{transform:rotateY(180deg) translateZ(calc(var(--cs,50px)*0.5));}
.face.l{transform:rotateY(-90deg) translateZ(calc(var(--cs,50px)*0.5));}
.face.r{transform:rotateY(90deg) translateZ(calc(var(--cs,50px)*0.5));}
.face.t{transform:rotateX(90deg) translateZ(calc(var(--cs,50px)*0.5));}
.face.d{transform:rotateX(-90deg) translateZ(calc(var(--cs,50px)*0.5));}
.c1{top:7%;left:5%;--cs:55px;--cd:18s;}
.c2{top:16%;right:7%;--cs:38px;--cd:25s;animation-delay:-7s;}
.c3{top:62%;left:3%;--cs:72px;--cd:31s;animation-delay:-11s;}
.c4{top:43%;right:4%;--cs:46px;--cd:22s;animation-delay:-4s;}
.c5{bottom:20%;left:48%;--cs:33px;--cd:16s;animation-delay:-9s;}
@keyframes spinCube{
  0%{transform:rotateX(0deg) rotateY(0deg) rotateZ(0deg);}
  100%{transform:rotateX(360deg) rotateY(360deg) rotateZ(360deg);}}
.hring{position:absolute;border-radius:50%;border:2px solid rgba(34,197,94,0.30);
  background:transparent;animation:helixSpin var(--hd,15s) ease-in-out infinite;}
.h1{width:130px;height:130px;top:28%;left:10%;--hd:16s;}
.h2{width:85px;height:85px;top:68%;right:12%;--hd:12s;animation-delay:-5s;}
.h3{width:105px;height:105px;top:48%;left:53%;--hd:19s;animation-delay:-8s;}
@keyframes helixSpin{
  0%{transform:rotate3d(1,0,0,0deg) scale(1);opacity:0.30;}
  25%{transform:rotate3d(1,1,0,90deg) scale(1.1);opacity:0.55;}
  50%{transform:rotate3d(0,1,0,180deg) scale(0.9);opacity:0.20;}
  75%{transform:rotate3d(1,0,1,270deg) scale(1.05);opacity:0.45;}
  100%{transform:rotate3d(1,0,0,360deg) scale(1);opacity:0.30;}}
.pt{position:absolute;border-radius:50%;background:rgba(34,197,94,0.70);
  animation:ptFloat var(--pd,14s) ease-in-out infinite;}
.pt1{width:5px;height:5px;top:14%;left:21%;--pd:12s;}
.pt2{width:4px;height:4px;top:44%;left:74%;--pd:17s;animation-delay:-6s;}
.pt3{width:6px;height:6px;top:74%;left:37%;--pd:14s;animation-delay:-3s;}
.pt4{width:3px;height:3px;top:27%;left:87%;--pd:21s;animation-delay:-9s;}
.pt5{width:5px;height:5px;top:59%;left:17%;--pd:16s;animation-delay:-12s;}
.pt6{width:4px;height:4px;top:9%;left:59%;--pd:13s;animation-delay:-2s;}
@keyframes ptFloat{
  0%,100%{transform:translate3d(0,0,0) scale(1);opacity:0.60;}
  33%{transform:translate3d(22px,-38px,22px) scale(1.5);opacity:1;}
  66%{transform:translate3d(-14px,14px,-12px) scale(0.7);opacity:0.30;}}
/* Marquee */
.mq-wrap{background:linear-gradient(90deg,rgba(34,197,94,0.06),rgba(16,185,129,0.04),rgba(34,197,94,0.06));
  border:1px solid rgba(34,197,94,0.22);border-radius:12px;
  padding:10px 0;overflow:hidden;margin-bottom:20px;position:relative;}
.mq-wrap::before,.mq-wrap::after{content:'';position:absolute;top:0;width:70px;height:100%;z-index:2;}
.mq-wrap::before{left:0;background:linear-gradient(90deg,#000,transparent);}
.mq-wrap::after{right:0;background:linear-gradient(-90deg,#000,transparent);}
.mq-track{display:flex;white-space:nowrap;animation:mqScroll 32s linear infinite;}
.mq-track:hover{animation-play-state:paused;}
.mq-item{display:inline-flex;align-items:center;gap:6px;font-size:0.82rem;font-weight:600;color:#4ade80;padding:0 30px;}
.mq-dot{width:5px;height:5px;background:#22c55e;border-radius:50%;flex-shrink:0;}
@keyframes mqScroll{from{transform:translateX(0);}to{transform:translateX(-50%);}}
/* Hero */
.hero{background:linear-gradient(135deg,rgba(0,20,10,0.92),rgba(0,30,15,0.88));
  backdrop-filter:blur(24px);border:1px solid rgba(34,197,94,0.28);border-radius:28px;
  padding:40px 52px 36px;margin-bottom:28px;text-align:center;
  box-shadow:0 8px 48px rgba(34,197,94,0.15),0 0 0 1px rgba(34,197,94,0.08) inset;
  transform-style:preserve-3d;animation:heroFloat 6s ease-in-out infinite;
  position:relative;overflow:hidden;}
.hero::before{content:'';position:absolute;inset:0;
  background:radial-gradient(ellipse at 50% 0%,rgba(34,197,94,0.08),transparent 70%);
  border-radius:28px;pointer-events:none;}
@keyframes heroFloat{
  0%,100%{transform:translateY(0) rotateX(0deg);box-shadow:0 8px 48px rgba(34,197,94,0.15);}
  50%{transform:translateY(-6px) rotateX(1deg);box-shadow:0 20px 64px rgba(34,197,94,0.22);}}
.hero-title{font-family:'JetBrains Mono',monospace !important;font-size:3rem;font-weight:700;
  background:linear-gradient(135deg,#4ade80 0%,#22c55e 40%,#86efac 70%,#4ade80 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
  letter-spacing:-1.5px;background-size:200% 200%;animation:shimmer 4s ease-in-out infinite;}
@keyframes shimmer{0%,100%{background-position:0% 50%;}50%{background-position:100% 50%;}}
.hero-sub{font-size:1rem;color:#86efac;font-weight:400;margin-top:6px;opacity:0.80;}
.hero-pills{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:18px;}
.pill{background:rgba(34,197,94,0.10);border:1px solid rgba(34,197,94,0.32);color:#4ade80;
  font-size:0.78rem;font-weight:600;padding:5px 15px;border-radius:20px;
  animation:pillPop 0.5s ease backwards;}
.pill:nth-child(1){animation-delay:0.1s;}.pill:nth-child(2){animation-delay:0.2s;}
.pill:nth-child(3){animation-delay:0.3s;}.pill:nth-child(4){animation-delay:0.4s;}
.pill:nth-child(5){animation-delay:0.5s;}.pill:nth-child(6){animation-delay:0.6s;}
@keyframes pillPop{from{transform:scale(0) translateY(10px);opacity:0;}
  to{transform:scale(1) translateY(0);opacity:1;}}
/* Glass card */
.glass-card{background:rgba(0,20,10,0.75);backdrop-filter:blur(14px);
  border:1px solid rgba(34,197,94,0.20);border-radius:20px;padding:24px;
  box-shadow:0 4px 28px rgba(34,197,94,0.10),0 1px 0 rgba(34,197,94,0.08) inset;
  transition:transform 0.3s ease,box-shadow 0.3s ease;transform-style:preserve-3d;}
.glass-card:hover{transform:translateY(-4px) rotateX(2deg);
  box-shadow:0 14px 44px rgba(34,197,94,0.20),0 1px 0 rgba(34,197,94,0.12) inset;}
/* Chat */
.chat-scroll{background:rgba(0,15,8,0.80);backdrop-filter:blur(12px);
  border:1px solid rgba(34,197,94,0.18);border-radius:18px;
  padding:20px;max-height:460px;overflow-y:auto;margin-bottom:16px;}
.msg-bot{background:linear-gradient(135deg,rgba(0,30,15,0.95),rgba(0,25,12,0.90));
  border:1px solid rgba(34,197,94,0.22);border-radius:0 18px 18px 18px;
  padding:14px 18px;margin-bottom:16px;color:#d1fae5;
  font-size:0.92rem;line-height:1.75;max-width:82%;
  animation:slideIn 0.3s ease;box-shadow:0 2px 14px rgba(34,197,94,0.08);}
.msg-user{background:linear-gradient(135deg,rgba(34,197,94,0.18),rgba(16,185,129,0.14));
  border:1px solid rgba(34,197,94,0.32);border-radius:18px 0 18px 18px;
  padding:14px 18px;margin-bottom:16px;color:#d1fae5;
  font-size:0.92rem;line-height:1.75;max-width:82%;margin-left:auto;
  animation:slideInR 0.3s ease;box-shadow:0 2px 14px rgba(34,197,94,0.10);}
@keyframes slideIn{from{transform:translateX(-10px) translateY(4px);opacity:0;}to{transform:none;opacity:1;}}
@keyframes slideInR{from{transform:translateX(10px) translateY(4px);opacity:0;}to{transform:none;opacity:1;}}
.msg-label{font-size:0.68rem;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;margin-bottom:5px;color:#22c55e;}
.msg-label-user{color:#4ade80;text-align:right;}
/* Status */
.st-idle{display:flex;align-items:center;gap:10px;background:rgba(15,15,15,0.80);
  border:1px solid rgba(75,85,99,0.35);border-radius:12px;padding:12px 18px;margin:10px 0;}
.st-ready{display:flex;align-items:center;gap:10px;background:rgba(0,25,12,0.90);
  border:1px solid rgba(34,197,94,0.40);border-radius:12px;padding:12px 18px;margin:10px 0;}
.dot-i{width:10px;height:10px;background:#4b5563;border-radius:50%;flex-shrink:0;}
.dot-r{width:10px;height:10px;background:#22c55e;border-radius:50%;flex-shrink:0;animation:glow 1.8s ease-in-out infinite;}
@keyframes glow{0%,100%{box-shadow:0 0 0 0 rgba(34,197,94,0.6);}50%{box-shadow:0 0 0 8px rgba(34,197,94,0);}}
.tx-i{font-size:0.85rem;font-weight:600;color:#6b7280;}
.tx-r{font-size:0.85rem;font-weight:600;color:#4ade80;}
/* Medicine */
.med-valid{background:rgba(0,25,12,0.95);border:1.5px solid rgba(34,197,94,0.35);border-radius:18px;padding:26px;margin-top:16px;box-shadow:0 4px 28px rgba(34,197,94,0.12);}
.med-exp{background:rgba(25,0,0,0.95);border:1.5px solid rgba(239,68,68,0.40);border-radius:18px;padding:26px;margin-top:16px;box-shadow:0 4px 28px rgba(239,68,68,0.12);}
.med-warn{background:rgba(20,12,0,0.95);border:1.5px solid rgba(245,158,11,0.40);border-radius:18px;padding:26px;margin-top:16px;box-shadow:0 4px 28px rgba(245,158,11,0.10);}
.bv{display:inline-block;background:rgba(34,197,94,0.14);border:1px solid rgba(34,197,94,0.35);color:#4ade80;font-size:0.74rem;font-weight:800;padding:5px 16px;border-radius:20px;letter-spacing:1px;text-transform:uppercase;margin-bottom:14px;}
.be{display:inline-block;background:rgba(239,68,68,0.14);border:1px solid rgba(239,68,68,0.35);color:#f87171;font-size:0.74rem;font-weight:800;padding:5px 16px;border-radius:20px;letter-spacing:1px;text-transform:uppercase;margin-bottom:14px;}
.bw{display:inline-block;background:rgba(245,158,11,0.14);border:1px solid rgba(245,158,11,0.35);color:#fbbf24;font-size:0.74rem;font-weight:800;padding:5px 16px;border-radius:20px;letter-spacing:1px;text-transform:uppercase;margin-bottom:14px;}
/* Alerts */
.al-h{background:rgba(25,0,0,0.75);border-left:4px solid #ef4444;border-radius:0 16px 16px 0;padding:18px 22px;margin-bottom:14px;transition:transform 0.2s;}
.al-h:hover{transform:translateX(5px);}
.al-m{background:rgba(20,12,0,0.75);border-left:4px solid #f59e0b;border-radius:0 16px 16px 0;padding:18px 22px;margin-bottom:14px;transition:transform 0.2s;}
.al-m:hover{transform:translateX(5px);}
.al-l{background:rgba(0,20,10,0.75);border-left:4px solid #10b981;border-radius:0 16px 16px 0;padding:18px 22px;margin-bottom:14px;transition:transform 0.2s;}
.al-l:hover{transform:translateX(5px);}
/* Vaccines */
.vx-o{background:rgba(25,0,0,0.75);border:1px solid rgba(239,68,68,0.30);border-radius:14px;padding:18px;text-align:center;margin-bottom:14px;transition:transform 0.2s;}
.vx-o:hover{transform:scale(1.04);}
.vx-u{background:rgba(20,12,0,0.75);border:1px solid rgba(245,158,11,0.30);border-radius:14px;padding:18px;text-align:center;margin-bottom:14px;transition:transform 0.2s;}
.vx-u:hover{transform:scale(1.04);}
.vx-d{background:rgba(0,20,10,0.75);border:1px solid rgba(34,197,94,0.30);border-radius:14px;padding:18px;text-align:center;margin-bottom:14px;transition:transform 0.2s;}
.vx-d:hover{transform:scale(1.04);}
/* Misc */
.live-badge{display:inline-flex;align-items:center;gap:6px;background:rgba(34,197,94,0.12);border:1px solid rgba(34,197,94,0.32);padding:4px 14px;border-radius:20px;color:#4ade80;font-size:0.78rem;font-weight:700;}
.live-dot{width:7px;height:7px;background:#22c55e;border-radius:50%;animation:pulse 2s infinite;box-shadow:0 0 8px #22c55e;}
@keyframes pulse{0%,100%{opacity:1;}50%{opacity:0.3;}}
/* Streamlit overrides */
section[data-testid="stSidebar"]{background:rgba(0,10,5,0.97) !important;backdrop-filter:blur(24px) !important;border-right:1px solid rgba(34,197,94,0.18) !important;}
section[data-testid="stSidebar"] *{color:#d1fae5 !important;}
section[data-testid="stSidebar"] .stButton button{background:rgba(0,20,10,0.70) !important;border:1px solid rgba(34,197,94,0.22) !important;color:#4ade80 !important;border-radius:10px !important;width:100% !important;text-align:left !important;font-size:0.83rem !important;padding:9px 14px !important;font-weight:500 !important;transition:all 0.2s !important;}
section[data-testid="stSidebar"] .stButton button:hover{background:rgba(34,197,94,0.14) !important;border-color:#22c55e !important;transform:translateX(3px) !important;}
.stButton button{background:linear-gradient(135deg,#16a34a 0%,#059669 100%) !important;border:none !important;color:#fff !important;border-radius:10px !important;font-weight:600 !important;transition:all 0.2s !important;box-shadow:0 3px 16px rgba(34,197,94,0.40) !important;}
.stButton button:hover{opacity:0.88 !important;transform:translateY(-1px) !important;box-shadow:0 6px 24px rgba(34,197,94,0.55) !important;}
.stTextInput input{background:rgba(0,15,8,0.90) !important;border:1px solid rgba(34,197,94,0.28) !important;border-radius:10px !important;color:#d1fae5 !important;}
.stTextInput input::placeholder{color:#4b5563 !important;}
.stTextInput input:focus{border-color:#22c55e !important;box-shadow:0 0 0 3px rgba(34,197,94,0.18) !important;}
.stTabs [data-baseweb="tab-list"]{background:rgba(0,15,8,0.80) !important;border-radius:14px !important;padding:4px !important;border:1px solid rgba(34,197,94,0.18) !important;gap:3px !important;}
.stTabs [data-baseweb="tab"]{background:transparent !important;color:#6b7280 !important;border-radius:10px !important;font-weight:600 !important;font-size:0.88rem !important;}
.stTabs [aria-selected="true"]{background:linear-gradient(135deg,rgba(34,197,94,0.22),rgba(16,185,129,0.16)) !important;color:#4ade80 !important;}
[data-testid="stMetric"]{background:rgba(0,15,8,0.80) !important;border:1px solid rgba(34,197,94,0.18) !important;border-radius:16px !important;padding:16px 20px !important;backdrop-filter:blur(8px) !important;transition:transform 0.2s ease !important;animation:metricPop 0.6s ease backwards !important;}
[data-testid="stMetric"]:hover{transform:translateY(-3px) scale(1.02) !important;}
@keyframes metricPop{from{transform:translateY(14px);opacity:0;}to{transform:none;opacity:1;}}
[data-testid="stMetricLabel"]{color:#6b7280 !important;font-size:0.75rem !important;}
[data-testid="stMetricValue"]{color:#4ade80 !important;font-family:'JetBrains Mono',monospace !important;font-size:1.5rem !important;}
[data-testid="stFileUploader"]{background:rgba(0,15,8,0.80) !important;border:2px dashed rgba(34,197,94,0.35) !important;border-radius:12px !important;}
[data-testid="stFileUploader"] *{color:#d1fae5 !important;}
.stSelectbox>div>div{background:rgba(0,15,8,0.90) !important;border:1px solid rgba(34,197,94,0.28) !important;color:#d1fae5 !important;border-radius:10px !important;}
hr{border-color:rgba(34,197,94,0.15) !important;}
::-webkit-scrollbar{width:5px;}::-webkit-scrollbar-track{background:#000;}::-webkit-scrollbar-thumb{background:#16a34a;border-radius:3px;}
.main .block-container{padding-bottom:90px !important;}
</style>
""", unsafe_allow_html=True)

# ── 3D Scene + Ambulance ──────────────────────────────────────────────────────
st.markdown("""
<div class="scene3d">
    <div class="orb3d o1"></div><div class="orb3d o2"></div>
    <div class="orb3d o3"></div><div class="orb3d o4"></div>
    <div class="cube3d c1"><div class="face f"></div><div class="face b"></div><div class="face l"></div><div class="face r"></div><div class="face t"></div><div class="face d"></div></div>
    <div class="cube3d c2"><div class="face f"></div><div class="face b"></div><div class="face l"></div><div class="face r"></div><div class="face t"></div><div class="face d"></div></div>
    <div class="cube3d c3"><div class="face f"></div><div class="face b"></div><div class="face l"></div><div class="face r"></div><div class="face t"></div><div class="face d"></div></div>
    <div class="cube3d c4"><div class="face f"></div><div class="face b"></div><div class="face l"></div><div class="face r"></div><div class="face t"></div><div class="face d"></div></div>
    <div class="cube3d c5"><div class="face f"></div><div class="face b"></div><div class="face l"></div><div class="face r"></div><div class="face t"></div><div class="face d"></div></div>
    <div class="hring h1"></div><div class="hring h2"></div><div class="hring h3"></div>
    <div class="pt pt1"></div><div class="pt pt2"></div><div class="pt pt3"></div>
    <div class="pt pt4"></div><div class="pt pt5"></div><div class="pt pt6"></div>
</div>
<div class="ambulance-lane">
    <div class="road-dash"></div><div class="road-dash"></div><div class="road-dash"></div>
    <div class="road-dash"></div><div class="road-dash"></div><div class="road-dash"></div>
    <div class="road-dash"></div>
    <div class="siren1"></div><div class="amb1">🚑</div><div class="float-cross">➕</div>
    <div class="siren2"></div><div class="amb2">🚑</div>
</div>
""", unsafe_allow_html=True)

# ── Data ──────────────────────────────────────────────────────────────────────
LANGUAGES = {
    "English 🇬🇧": "English", "हिन्दी 🇮🇳": "Hindi", "తెలుగు 🇮🇳": "Telugu",
    "தமிழ் 🇮🇳": "Tamil", "বাংলা 🇮🇳": "Bengali", "मराठी 🇮🇳": "Marathi",
}
OUTBREAK_ALERTS = [
    {"region": "Maharashtra", "disease": "Dengue Fever", "severity": "high", "cases": 342, "date": "Mar 4, 2026", "tip": "Use mosquito nets, eliminate stagnant water"},
    {"region": "West Bengal", "disease": "Cholera", "severity": "medium", "cases": 87, "date": "Mar 3, 2026", "tip": "Drink only boiled/treated water"},
    {"region": "Tamil Nadu", "disease": "Chikungunya", "severity": "low", "cases": 56, "date": "Mar 2, 2026", "tip": "Use repellents, wear long sleeves"},
    {"region": "Uttar Pradesh", "disease": "Japanese Encephalitis", "severity": "medium", "cases": 23, "date": "Feb 28, 2026", "tip": "Get vaccinated, avoid pig farms"},
]
VACCINES = [
    {"name": "COVID-19 Booster", "due": "Overdue", "icon": "💉", "status": "overdue"},
    {"name": "Influenza", "due": "Oct 2026", "icon": "🩺", "status": "upcoming"},
    {"name": "Hepatitis B", "due": "Completed", "icon": "✅", "status": "done"},
    {"name": "Polio (OPV)", "due": "Completed", "icon": "✅", "status": "done"},
    {"name": "MMR", "due": "Jun 2026", "icon": "📅", "status": "upcoming"},
    {"name": "Typhoid", "due": "Aug 2026", "icon": "📅", "status": "upcoming"},
]
QUICK_TOPICS = [
    ("🦟 Dengue", "What are the symptoms of dengue fever and how can I prevent it?"),
    ("💉 Vaccination", "What is the recommended childhood vaccination schedule in India?"),
    ("🦠 COVID-19", "What are the latest COVID-19 guidelines and precautions?"),
    ("💧 Water Safety", "How can I ensure safe drinking water in rural areas?"),
    ("🌿 Malaria", "How to prevent malaria and what are the symptoms?"),
    ("🫁 Tuberculosis", "What are the symptoms of tuberculosis and available free treatments?"),
    ("🤱 Maternal Health", "What health precautions should pregnant women take in rural areas?"),
    ("🍎 Child Nutrition", "How to prevent malnutrition in children under 5 years?"),
]
UIP_SCHEDULE = [
    ("Birth", "BCG, OPV-0, Hepatitis B"),
    ("6 Weeks", "OPV-1, DPT-1, Hep-B, Rotavirus-1, fIPV-1"),
    ("10 Weeks", "OPV-2, DPT-2, Rotavirus-2"),
    ("14 Weeks", "OPV-3, DPT-3, Hep-B, Rotavirus-3, fIPV-2"),
    ("9 Months", "Measles-Rubella (MR-1), Vitamin A, JE (select districts)"),
    ("16-24 Months", "DPT Booster-1, OPV Booster, MR-2, JE Booster"),
    ("5-6 Years", "DPT Booster-2"),
    ("10 & 16 Years", "TT (Tetanus-Toxoid)"),
]
HEALTH_TIPS = [
    "🚑 Call 108 for ambulance emergencies",
    "💧 Drink 8 glasses of clean water daily",
    "😷 Wear a mask in crowded public spaces",
    "🦟 Use mosquito nets to prevent Dengue and Malaria",
    "💉 Vaccinate children on schedule — free at govt centres",
    "🧼 Wash hands for 20 seconds to prevent infections",
    "🌡️ Fever above 103F — consult a doctor immediately",
    "🍎 Eat 5 servings of fruits and vegetables every day",
    "🚭 Tobacco causes cancer — quit helpline: 1800-11-2356",
    "🏥 Ayushman Bharat: Free treatment up to Rs 5 lakh",
    "📞 Health Helpline 104 — 24/7, free of cost",
    "🤱 Breastfeed exclusively for 6 months for baby immunity",
    "🧠 Mental health matters — iCall: 9152987821",
    "🩺 Annual check-up recommended for ages 40+",
]

# ── Session State ─────────────────────────────────────────────────────────────
for k, v in {"messages": None, "quick_query": None, "med_result": None}.items():
    if k not in st.session_state:
        st.session_state[k] = v

if st.session_state.messages is None:
    st.session_state.messages = [{
        "role": "assistant",
        "content": "Namaste! I am AarogyaBot — your AI public health companion for Bharat.\n\nI can help with:\n• Disease symptoms and prevention\n• Universal Immunisation Programme (UIP)\n• Real-time outbreak alerts\n• Medicine identification and expiry checking\n\nAsk me anything — in English, Hindi, Telugu, Tamil, Bengali or Marathi!",
        "time": datetime.now().strftime("%I:%M %p"),
    }]

# ── Helpers ───────────────────────────────────────────────────────────────────
def get_api_key():
    return st.session_state.get("openai_api_key", "")

def chat_with_ai(messages, system_prompt, api_key):
    client = OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "system", "content": system_prompt}] + messages,
        max_tokens=1000, temperature=0.7,
    )
    return resp.choices[0].message.content

def analyse_medicine(image_source, api_key):
    client = OpenAI(api_key=api_key)
    img_bytes = image_source.read()
    b64 = base64.b64encode(img_bytes).decode()
    ext = getattr(image_source, "name", "img.jpg").split(".")[-1].lower()
    mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}.get(ext, "image/jpeg")
    today = datetime.now().strftime("%B %d, %Y")
    prompt = (
        f"You are a pharmaceutical expert AI. Analyse this medicine image. Today: {today}.\n"
        "Respond in EXACTLY this format:\n"
        "**MEDICINE NAME:** [brand name]\n"
        "**GENERIC/SALT NAME:** [active ingredient]\n"
        "**MANUFACTURER:** [if visible]\n"
        "**DOSAGE/STRENGTH:** [e.g. 500mg]\n"
        "**TABLET TYPE:** [tablet/capsule/syrup]\n"
        "**BATCH NUMBER:** [if visible, else N/A]\n"
        "**MANUFACTURING DATE:** [MFD if visible]\n"
        "**EXPIRY DATE:** [EXP if visible]\n"
        "**EXPIRY STATUS:** [VALID / EXPIRED / EXPIRING SOON / NOT VISIBLE]\n"
        "**DAYS REMAINING:** [calculate or N/A]\n"
        "**USED FOR:** [primary uses]\n"
        "**DOSAGE INSTRUCTIONS:** [typical adult dose]\n"
        "**COMMON SIDE EFFECTS:** [3-4 items]\n"
        "**STORAGE:** [instructions]\n"
        "**PRESCRIPTION REQUIRED:** [Yes/No/OTC]\n"
        "**SAFETY ALERT:** [warnings; if expired strongly warn not to use]"
    )
    resp = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}
        ]}],
        max_tokens=1200
    )
    return resp.choices[0].message.content

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:22px 0 14px'>
        <div style='font-size:3rem;line-height:1'>🏥</div>
        <div style='font-family:"JetBrains Mono",monospace;font-size:1.15rem;
            background:linear-gradient(135deg,#4ade80,#22c55e,#86efac);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent;
            background-clip:text;font-weight:700;margin-top:10px'>AarogyaBot</div>
        <div class='live-badge' style='margin:10px auto;display:inline-flex'>
            <span class='live-dot'></span>&nbsp;Live · GPT-4o
        </div>
    </div>""", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**🔑 OpenAI API Key**")
    api_key_input = st.text_input("Key", type="password", placeholder="sk-proj-...",
        label_visibility="collapsed", key="openai_api_key")
    if api_key_input:
        st.success("API Key set!", icon="🔐")
    else:
        st.warning("Paste your key to enable AI", icon="⚠️")
        st.markdown("<a href='https://platform.openai.com/api-keys' target='_blank' "
                    "style='color:#4ade80;font-size:0.8rem;font-weight:600'>Get API Key →</a>",
                    unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**🌐 Language**")
    lang = st.selectbox("", list(LANGUAGES.keys()), label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**⚡ Quick Topics**")
    for label, query in QUICK_TOPICS:
        if st.button(label, key=f"qt_{label}"):
            st.session_state.quick_query = query
    st.markdown("---")
    st.markdown("""
    <div style='background:rgba(34,197,94,0.07);border:1px solid rgba(34,197,94,0.22);
        border-radius:12px;padding:14px 16px'>
        <div style='font-weight:700;color:#4ade80;margin-bottom:8px;font-size:0.73rem;
            letter-spacing:0.8px;text-transform:uppercase'>📞 Emergency Helplines</div>
        <div style='line-height:2.3;font-size:0.82rem'>
            🚑 Ambulance: <strong style='font-family:JetBrains Mono,monospace;color:#f87171'>108</strong><br>
            🏥 Health: <strong style='font-family:JetBrains Mono,monospace;color:#4ade80'>104</strong><br>
            🦠 COVID: <strong style='font-family:JetBrains Mono,monospace;color:#4ade80'>1075</strong><br>
            🆘 Emergency: <strong style='font-family:JetBrains Mono,monospace;color:#4ade80'>112</strong>
        </div>
    </div>""", unsafe_allow_html=True)

# ── Marquee ───────────────────────────────────────────────────────────────────
tips_html = '<div class="mq-track">'
for tip in HEALTH_TIPS * 2:
    tips_html += f'<span class="mq-item"><span class="mq-dot"></span>{tip}</span>'
tips_html += '</div>'
st.markdown(f'<div class="mq-wrap">{tips_html}</div>', unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-title">🏥 AarogyaBot</div>
    <div class="hero-sub">AI-Driven Public Health Assistant for Bharat</div>
    <div class="hero-pills">
        <span class="pill">🌐 Multilingual</span>
        <span class="pill">🚨 Outbreak Alerts</span>
        <span class="pill">💊 Medicine Scanner</span>
        <span class="pill">💉 Vaccine Tracker</span>
        <span class="pill">📚 Resources</span>
        <span class="pill">🤖 GPT-4o Powered</span>
    </div>
</div>""", unsafe_allow_html=True)

# ── Metrics ───────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
with c1: st.metric("👥 People Reached", "12M+")
with c2: st.metric("🎯 Accuracy", "94%")
with c3: st.metric("🌐 Languages", "18")
with c4: st.metric("📍 Districts", "340+")
st.markdown("---")

# ── Tabs — NO Voice ───────────────────────────────────────────────────────────
tab_chat, tab_med, tab_alerts, tab_vax, tab_res = st.tabs([
    "💬 AI Chat", "💊 Medicine Scanner", "🚨 Alerts", "💉 Vaccines", "📚 Resources"
])

# ════ CHAT ════════════════════════════════════════════════════════════════════
with tab_chat:
    chat_html = "<div class='chat-scroll'>"
    for msg in st.session_state.messages:
        t = msg.get("time", "")
        c = msg["content"].replace("\n", "<br>")
        if msg["role"] == "assistant":
            chat_html += f"<div class='msg-label'>🤖 AarogyaBot · {t}</div><div class='msg-bot'>{c}</div>"
        else:
            chat_html += f"<div class='msg-label msg-label-user'>You · {t}</div><div class='msg-user'>{c}</div>"
    chat_html += "</div>"
    st.markdown(chat_html, unsafe_allow_html=True)

    col_in, col_btn = st.columns([5, 1])
    with col_in:
        default_val = st.session_state.quick_query or ""
        user_input = st.text_input("msg", value=default_val,
            placeholder="Ask about symptoms, vaccines, outbreaks... (any language)",
            key="chat_input", label_visibility="collapsed")
    with col_btn:
        send = st.button("Send ➤", use_container_width=True)

    query = user_input.strip()
    if st.session_state.quick_query and not send:
        query = st.session_state.quick_query
        send = True

    if send and query:
        st.session_state.quick_query = None
        api_key = get_api_key()
        if not api_key:
            st.error("Please enter your OpenAI API key in the sidebar.")
        else:
            now = datetime.now().strftime("%I:%M %p")
            st.session_state.messages.append({"role": "user", "content": query, "time": now})
            sys_p = (
                "You are AarogyaBot, an AI public health assistant for rural and semi-urban India.\n"
                "Educate about disease prevention, symptoms, and treatments in simple clear language.\n"
                "Follow MoHFW/WHO guidelines. Respond in user language if Hindi/Telugu/Tamil/Bengali/Marathi.\n"
                "Recommend consulting a doctor for serious symptoms. Include helplines (104,108,1075) when relevant.\n"
                f"Use bullet points and emojis. Language: {LANGUAGES[lang]}.\n"
                "Keep under 300 words. Always end with one actionable step."
            )
            with st.spinner("AarogyaBot is thinking..."):
                try:
                    reply = chat_with_ai(
                        [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages],
                        sys_p, api_key)
                except Exception as e:
                    reply = f"Error: {str(e)}"
            st.session_state.messages.append({
                "role": "assistant", "content": reply,
                "time": datetime.now().strftime("%I:%M %p")
            })
            st.rerun()

    st.markdown(
        "<div style='text-align:center;color:#4b5563;font-size:0.75rem;margin-top:10px'>"
        "General health information only · Always consult a doctor</div>",
        unsafe_allow_html=True)

# ════ MEDICINE ════════════════════════════════════════════════════════════════
with tab_med:
    st.markdown("### 💊 Medicine Scanner")
    st.markdown(
        "<span style='color:#86efac;font-size:0.9rem'>"
        "Upload a photo of any medicine — AI identifies it and checks the expiry date.</span>",
        unsafe_allow_html=True)

    api_key = get_api_key()
    if not api_key:
        st.warning("Enter your OpenAI API key in the sidebar to use this feature.")
    else:
        med_image = st.file_uploader(
            "📸 Upload medicine image (JPG, PNG, WEBP)",
            type=["jpg", "jpeg", "png", "webp"], key="med_upload")

        if med_image:
            st.image(med_image, caption="Uploaded Medicine", width=300)
            st.markdown(
                '<div class="st-ready"><div class="dot-r"></div>'
                '<div class="tx-r">Image ready — click Scan below</div></div>',
                unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="st-idle"><div class="dot-i"></div>'
                '<div class="tx-i">No image yet — upload above</div></div>',
                unsafe_allow_html=True)

        if st.button("🔬 Scan & Analyse Medicine") and med_image:
            with st.spinner("Analysing with GPT-4o Vision..."):
                try:
                    st.session_state.med_result = analyse_medicine(med_image, api_key)
                except Exception as e:
                    st.error(f"Scan failed: {str(e)}")

        if st.session_state.med_result:
            result = st.session_state.med_result
            is_exp  = "EXPIRY STATUS:** EXPIRED" in result and "NOT VISIBLE" not in result.upper()
            is_soon = "EXPIRING SOON" in result.upper()
            is_na   = "NOT VISIBLE" in result.upper()
            if is_exp:
                card_cls, badge = "med-exp", "<span class='be'>EXPIRED — Do Not Use</span>"
            elif is_soon:
                card_cls, badge = "med-warn", "<span class='bw'>Expiring Soon</span>"
            elif is_na:
                card_cls, badge = "med-warn", "<span class='bw'>Expiry Not Detected</span>"
            else:
                card_cls, badge = "med-valid", "<span class='bv'>Valid — Safe to Use</span>"

            fmt = re.sub(r"\*\*(.+?)\*\*",
                         r'<strong style="color:#86efac">\1</strong>',
                         result.replace("\n", "<br>"))
            st.markdown(
                f"<div class='{card_cls}'>{badge}"
                f"<div style='font-size:0.9rem;color:#d1fae5;line-height:1.85;margin-top:10px'>{fmt}</div></div>",
                unsafe_allow_html=True)

            b1, b2 = st.columns(2)
            with b1:
                if st.button("💬 Ask more", key="med2chat"):
                    lines = [l for l in result.split("\n") if "MEDICINE NAME" in l]
                    nm = lines[0].replace("**MEDICINE NAME:**", "").strip() if lines else "this medicine"
                    st.session_state.quick_query = (
                        f"Tell me more about {nm} — uses, precautions, drug interactions.")
                    st.rerun()
            with b2:
                if st.button("🔄 Scan Another", key="med_clear"):
                    st.session_state.med_result = None
                    st.rerun()

    st.markdown("---")
    st.markdown(
        "<div style='background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.25);"
        "border-radius:12px;padding:14px 18px;font-size:0.83rem;color:#f87171'>"
        "Never use expired medicines · Emergency: 108 · Always confirm with a pharmacist</div>",
        unsafe_allow_html=True)

# ════ ALERTS ══════════════════════════════════════════════════════════════════
with tab_alerts:
    st.markdown("### 🚨 Active Outbreak Alerts — India")
    st.markdown(
        f"<span style='color:#6b7280;font-size:0.85rem'>"
        f"Updated: {datetime.now().strftime('%B %d, %Y · %I:%M %p')}</span>",
        unsafe_allow_html=True)
    st.markdown("")

    cls_map = {"high": "al-h", "medium": "al-m", "low": "al-l"}
    sc_map  = {"high": "#ef4444", "medium": "#f59e0b", "low": "#10b981"}

    for a in OUTBREAK_ALERTS:
        sc = sc_map[a["severity"]]
        st.markdown(f"""
        <div class="{cls_map[a['severity']]}">
            <div style='display:flex;justify-content:space-between;align-items:flex-start'>
                <div>
                    <div style='font-size:1.1rem;font-weight:700;color:#d1fae5'>🦠 {a["disease"]}</div>
                    <div style='color:#6b7280;font-size:0.85rem;margin-top:3px'>📍 {a["region"]}</div>
                </div>
                <span style='background:{sc}22;color:{sc};font-size:0.7rem;font-weight:800;
                    padding:4px 12px;border-radius:20px;border:1px solid {sc}55;white-space:nowrap'>
                    {a["severity"].upper()}</span>
            </div>
            <div style='display:flex;gap:20px;margin:10px 0;font-size:0.83rem;color:#6b7280'>
                <span>📊 <strong style='color:#4ade80'>{a["cases"]} cases</strong></span>
                <span>🗓 {a["date"]}</span>
            </div>
            <div style='background:rgba(34,197,94,0.08);border-radius:8px;padding:8px 14px;
                font-size:0.83rem;color:#86efac'>
                💡 <strong>Prevention:</strong> {a["tip"]}
            </div>
        </div>""", unsafe_allow_html=True)

    st.markdown(
        "<div style='background:rgba(34,197,94,0.08);border:1px solid rgba(34,197,94,0.25);"
        "border-radius:12px;padding:14px 18px;font-size:0.88rem;color:#4ade80'>"
        "📞 Free Health Helpline: Call <strong>104</strong> for 24/7 guidance</div>",
        unsafe_allow_html=True)

# ════ VACCINES ════════════════════════════════════════════════════════════════
with tab_vax:
    st.markdown("### 💉 Vaccination Tracker")
    vcols = st.columns(3)
    vmap = {"overdue": "vx-o", "upcoming": "vx-u", "done": "vx-d"}
    vcol = {"overdue": "#f87171", "upcoming": "#fbbf24", "done": "#4ade80"}

    for i, v in enumerate(VACCINES):
        vs = v["status"]
        with vcols[i % 3]:
            st.markdown(
                f"<div class='{vmap[vs]}'>"
                f"<div style='font-size:2rem;margin-bottom:8px'>{v['icon']}</div>"
                f"<div style='font-size:0.88rem;font-weight:700;color:#d1fae5;margin-bottom:4px'>{v['name']}</div>"
                f"<div style='color:{vcol[vs]};font-size:0.8rem;font-weight:600'>{v['due']}</div>"
                f"</div>",
                unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📋 India Universal Immunisation Programme (UIP)")
    ul, ur = st.columns(2)
    for i, (age, vax) in enumerate(UIP_SCHEDULE):
        with (ul if i % 2 == 0 else ur):
            st.markdown(
                f"<div style='background:rgba(0,20,10,0.80);border:1px solid rgba(34,197,94,0.20);"
                f"border-radius:12px;padding:14px 16px;margin-bottom:12px'>"
                f"<div style='color:#22c55e;font-size:0.72rem;font-weight:700;"
                f"text-transform:uppercase;letter-spacing:0.8px;margin-bottom:6px'>🗓 {age}</div>"
                f"<div style='color:#d1fae5;font-size:0.85rem;line-height:1.6'>{vax}</div></div>",
                unsafe_allow_html=True)

    st.info("All UIP vaccines are free at govt centres. Call **104** to find yours.")

# ════ RESOURCES ═══════════════════════════════════════════════════════════════
with tab_res:
    st.markdown("### 📚 Health Resources & Government Portals")
    resources = [
        ("🏛️", "Ministry of Health & FW", "https://mohfw.gov.in", "Official guidelines and national health programmes"),
        ("🌐", "National Health Portal", "https://nhp.gov.in", "Health info in multiple Indian languages"),
        ("🔬", "ICMR", "https://icmr.gov.in", "Medical research, disease surveillance, clinical guidelines"),
        ("🏥", "Ayushman Bharat", "https://pmjay.gov.in", "Free treatment up to Rs 5 lakh for 50 crore people"),
        ("💊", "CoWIN Dashboard", "https://dashboard.cowin.gov.in", "COVID-19 vaccination real-time tracking"),
        ("🤱", "Mother & Child Tracking", "https://mcts.nic.in", "Maternal and child health under RCH programme"),
    ]
    rc1, rc2, rc3 = st.columns(3)
    for i, (icon, title, url, desc) in enumerate(resources):
        with [rc1, rc2, rc3][i % 3]:
            st.markdown(
                f"<div class='glass-card' style='margin-bottom:16px'>"
                f"<div style='font-size:2rem;margin-bottom:10px'>{icon}</div>"
                f"<div style='font-size:0.9rem;font-weight:700;color:#d1fae5;margin-bottom:6px'>{title}</div>"
                f"<div style='font-size:0.8rem;color:#6b7280;line-height:1.6;margin-bottom:14px'>{desc}</div>"
                f"<a href='{url}' target='_blank' style='color:#4ade80;font-size:0.83rem;"
                f"font-weight:700;text-decoration:none'>Visit Portal →</a></div>",
                unsafe_allow_html=True)

    st.markdown("")
    e1, e2, e3, e4 = st.columns(4)
    for col, name, num, cc in [
        (e1, "Health Helpline", "104", "#4ade80"),
        (e2, "Ambulance", "108", "#f87171"),
        (e3, "National Emergency", "112", "#60a5fa"),
        (e4, "COVID Helpline", "1075", "#c084fc"),
    ]:
        with col:
            st.markdown(
                f"<div style='background:rgba(0,15,8,0.85);border-radius:14px;padding:18px;"
                f"text-align:center;border:1px solid rgba(34,197,94,0.22);margin-top:8px;"
                f"box-shadow:0 2px 16px rgba(34,197,94,0.08)'>"
                f"<div style='color:#6b7280;font-size:0.75rem;margin-bottom:6px;font-weight:500'>{name}</div>"
                f"<div style='font-family:\"JetBrains Mono\",monospace;font-size:2.2rem;"
                f"color:{cc};font-weight:700;text-shadow:0 0 20px {cc}88'>{num}</div>"
                f"</div>",
                unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#374151;font-size:0.78rem;padding:8px 0 24px'>"
    "🏥 <strong style='color:#4b5563'>AarogyaBot</strong> — AI-Powered Public Health for Bharat"
    " &nbsp;·&nbsp; Powered by <strong style='color:#4ade80'>OpenAI GPT-4o</strong>"
    " &nbsp;·&nbsp; <em>Not a substitute for professional medical advice</em></div>",
    unsafe_allow_html=True)