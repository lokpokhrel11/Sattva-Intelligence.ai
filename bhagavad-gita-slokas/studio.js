(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  let ctx, monitor, mix, droneBus, timer, recorder, mic, source, destination, url, pending=false, recording=false, sequence=0, pageSession=0, musicRequest=0;
  const voices = new Set();
  const status = msg => $('rec-status').textContent=msg;
  // iPhones mute Web Audio in silent mode unless the page asks for a playback session.
  // Older iOS versions have no such setting; there a silent looping media element does it.
  let silent=null;
  function audioMode(type){
    try{ if(navigator.audioSession){navigator.audioSession.type=type;return true;} }catch{}
    return false;
  }
  function unmute(){
    if(recording||pending) return;
    if(audioMode('playback')||!/iP(hone|ad|od)|Macintosh/.test(navigator.userAgent)||!navigator.maxTouchPoints) return;
    if(!silent){
      const rate=8000, bytes=new DataView(new ArrayBuffer(44+rate));
      const put=(at,text)=>[...text].forEach((c,i)=>bytes.setUint8(at+i,c.charCodeAt(0)));
      put(0,'RIFF');bytes.setUint32(4,36+rate,true);put(8,'WAVEfmt ');bytes.setUint32(16,16,true);bytes.setUint16(20,1,true);bytes.setUint16(22,1,true);
      bytes.setUint32(24,rate,true);bytes.setUint32(28,rate,true);bytes.setUint16(32,1,true);bytes.setUint16(34,8,true);put(36,'data');bytes.setUint32(40,rate,true);
      for(let i=44;i<44+rate;i++)bytes.setUint8(i,128);
      silent=new Audio(URL.createObjectURL(new Blob([bytes],{type:'audio/wav'})));silent.loop=true;silent.setAttribute('playsinline','');
    }
    silent.play().catch(()=>{});
  }
  async function audio() {
    if (!ctx) {
      const AC=window.AudioContext||window.webkitAudioContext;
      if (!AC) throw Error('Web Audio unavailable');
      ctx=new AC(); droneBus=ctx.createGain(); monitor=ctx.createGain(); mix=ctx.createGain();
      const limiter=ctx.createDynamicsCompressor(); limiter.threshold.value=-10; limiter.ratio.value=12;
      droneBus.connect(limiter); limiter.connect(monitor); monitor.connect(ctx.destination); limiter.connect(mix); volume();
    }
    if(ctx.state!=='running') await ctx.resume();
  }
  function volume(){ if(droneBus) droneBus.gain.setTargetAtTime(Number($('drone-volume').value)/100*1.3,ctx.currentTime,0.05); }
  function pluck(){
    const now=ctx.currentTime, sa=Number($('drone-key').value), f=sa*[1.5,2,2,1][sequence++%4];
    const envelope=ctx.createGain(); envelope.gain.setValueAtTime(0.0001,now); envelope.gain.exponentialRampToValueAtTime(0.34,now+0.045); envelope.gain.exponentialRampToValueAtTime(0.0001,now+4.5); envelope.connect(droneBus);
    const group=[]; [1,2,3,4,5,6].forEach((h,i)=>{const o=ctx.createOscillator(), g=ctx.createGain(); o.frequency.value=f*h; o.detune.value=i%2?1.5:-1.5; g.gain.value=[1,.6,.5,.4,.28,.2][i]; o.connect(g);g.connect(envelope);o.start(now);o.stop(now+4.6);group.push(o);voices.add(o);o.onended=()=>{voices.delete(o);o.disconnect();g.disconnect();if(group.every(x=>!voices.has(x)))envelope.disconnect();};});
  }
  // A slow, soft flute line on the five notes of Bhūpālī (Sa Re Ga Pa Dha) over the drone.
  let flute=null, note=2;
  const scale=[1,9/8,5/4,3/2,5/3,2];
  function playFlute(){
    const now=ctx.currentTime+0.05, length=2.6+Math.random()*2.2, rest=Math.random()<0.3?2.4:0.2;
    note=Math.max(0,Math.min(scale.length-1,note+[-2,-1,-1,1,1,2][Math.floor(Math.random()*6)]));
    const f=Number($('drone-key').value)*2*scale[note];
    const envelope=ctx.createGain(), soften=ctx.createBiquadFilter(), echo=ctx.createDelay(1), echoGain=ctx.createGain(), sway=ctx.createOscillator(), depth=ctx.createGain();
    soften.type='lowpass';soften.frequency.value=1400;echo.delayTime.value=0.42;echoGain.gain.value=0.3;
    envelope.gain.setValueAtTime(0,now);envelope.gain.linearRampToValueAtTime(0.2,now+0.7);envelope.gain.setValueAtTime(0.2,now+length-1);envelope.gain.linearRampToValueAtTime(0,now+length);
    sway.frequency.value=4.6;depth.gain.setValueAtTime(0,now);depth.gain.linearRampToValueAtTime(f*0.005,now+1.4);sway.connect(depth);
    envelope.connect(soften);soften.connect(droneBus);soften.connect(echo);echo.connect(echoGain);echoGain.connect(droneBus);
    const group=[sway];
    [[1,1],[2,0.22],[3,0.06]].forEach(([h,level])=>{const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.value=f*h;g.gain.value=level;depth.connect(o.frequency);o.connect(g);g.connect(envelope);group.push(o);});
    group.forEach(o=>{o.start(now);o.stop(now+length+0.1);voices.add(o);o.onended=()=>{voices.delete(o);o.disconnect();if(group.every(x=>!voices.has(x)))setTimeout(()=>{envelope.disconnect();soften.disconnect();echo.disconnect();echoGain.disconnect();},900);};});
    flute=setTimeout(playFlute,(length+rest)*1000);
  }
  function setFlute(){clearTimeout(flute);flute=null;if(timer&&$('music-style').value==='flute')flute=setTimeout(playFlute,1800);}
  async function startMusic(){if(timer)return;const request=++musicRequest;try{unmute();await audio();if(timer||request!==musicRequest)return;sequence=0;pluck();timer=setInterval(pluck,1500);setFlute();$('drone-toggle').textContent='संगीत रोक्नुहोस्';}catch(e){status('संगीत उपलब्ध छैन: '+e.message);}}
  $('music-style').addEventListener('change',setFlute);
  function stopDrone(){musicRequest++;silent?.pause();clearInterval(timer);timer=null;clearTimeout(flute);flute=null;for(const o of voices){try{o.stop();}catch{}} $('drone-toggle').textContent='संगीत सुरु गर्नुहोस्';}
  $('drone-toggle').addEventListener('click',()=>{if(timer)stopDrone();else startMusic();});
  $('drone-volume').addEventListener('input',volume);
  function cleanup(){if(source){source.disconnect();source=null;}if(destination){try{mix.disconnect(destination);}catch{} destination.stream.getTracks().forEach(t=>t.stop());destination=null;}if(mic){mic.getTracks().forEach(t=>t.stop());mic=null;}}
  function reset(){recording=false;pending=false;if(timer)unmute();else audioMode('auto');$('btn-record').disabled=false;$('btn-record').classList.remove('recording');$('btn-record').textContent='स्वर रेकर्ड गर्नुहोस्';$('mix-drone').disabled=false;}
  async function toggleRecording(){
    if(pending)return;
    if(recording){pending=true;$('btn-record').disabled=true;recorder.stop();return;}
    pending=true;$('btn-record').disabled=true;
    const session=pageSession;
    try{
      if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder)throw Error('Microphone recording requires a supported HTTPS browser');
      silent?.pause();audioMode('play-and-record');
      const include=$('mix-drone').checked; if(include)await audio();
      const microphone=await navigator.mediaDevices.getUserMedia({audio:true});
      if(session!==pageSession){microphone.getTracks().forEach(track=>track.stop());return;}
      mic=microphone;
      let stream=mic;
      if(include){destination=ctx.createMediaStreamDestination();source=ctx.createMediaStreamSource(mic);source.connect(destination);mix.connect(destination);stream=destination.stream;}
      const chunks=[];recorder=new MediaRecorder(stream);
      recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
      recorder.onerror=()=>{if(session!==pageSession)return;cleanup();reset();status('रेकर्डिङ असफल भयो।');};
      recorder.onstop=()=>{if(session!==pageSession)return;const type=recorder.mimeType||chunks[0]?.type||'application/octet-stream';const blob=new Blob(chunks,{type});cleanup();reset();if(!blob.size){status('रेकर्डिङ खाली छ।');return;}if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(blob);$('audio-player').src=url;$('audio-player').style.display='block';const save=$('save-chant');save.href=url;save.download='gita-chant-'+new Date().toISOString().replace(/[:.]/g,'-')+'.'+(type.includes('mp4')?'m4a':type.includes('ogg')?'ogg':type.includes('webm')?'webm':'audio');save.hidden=false;status('रेकर्डिङ तयार छ — सुन्नुहोस् वा सुरक्षित गर्नुहोस्।');};
      $('audio-player').pause();recorder.start();recording=true;pending=false;$('btn-record').disabled=false;$('btn-record').classList.add('recording');$('btn-record').textContent='■ रोक्नुहोस्';$('mix-drone').disabled=true;status('रेकर्ड हुँदैछ…');
    }catch(e){if(session!==pageSession)return;cleanup();reset();status('रेकर्डिङ सुरु भएन: '+e.message);}
  }
  window.chantStudio={toggleRecording,startMusic,stopMusic:stopDrone,musicOn:()=>Boolean(timer)};
  window.addEventListener('pagehide',()=>{
    pageSession++;
    stopDrone();
    if(recording&&recorder.state!=='inactive')recorder.stop();
    cleanup();
    reset();
  });
})();
