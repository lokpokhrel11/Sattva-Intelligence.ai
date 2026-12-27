(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  // Background music is a pair of ordinary sound files in one <audio> element. Sound made
  // with Web Audio is muted by silent mode and unreliable in an iPhone home-screen app.
  const FILES={flute:'./audio/tanpura-flute.mp3',tanpura:'./audio/tanpura.mp3'};
  const RECORDED_SA=130.81;
  const music=$('music-player');
  let playing=false, ctx, musicNode, recorder, mic, source, destination, url, pending=false, recording=false, pageSession=0;
  const status = msg => $('rec-status').textContent=msg;
  const say = msg => { $('music-status').textContent=msg; };
  function tune(){
    music.preservesPitch=false;music.webkitPreservesPitch=false;
    music.defaultPlaybackRate=music.playbackRate=Number($('drone-key').value)/RECORDED_SA;
  }
  function volume(){ music.volume=Number($('drone-volume').value)/100; }
  function button(){ $('drone-toggle').textContent=playing?'संगीत रोक्नुहोस्':'संगीत सुरु गर्नुहोस्'; }
  // Call straight from a tap: phones refuse sound that starts any other way.
  function startMusic(){
    const file=FILES[$('music-style').value];
    if(music.getAttribute('src')!==file) music.src=file;
    tune();volume();playing=true;button();say('संगीत खुल्दैछ…');
    music.play().catch(error=>{
      if(error.name==='AbortError'||!playing)return;
      playing=false;button();say(`संगीत बजेन (${error.name})।`);
    });
  }
  function stopMusic(){playing=false;music.pause();button();say('');}
  music.addEventListener('playing',()=>{if(playing)say('संगीत बज्दैछ। सुनिएन भने फोनको आवाज बढाउनुहोस्।');});
  music.addEventListener('pause',()=>{if(playing&&!music.ended){playing=false;button();say('');}});
  music.addEventListener('error',()=>{if(!music.error)return;playing=false;button();say(`संगीत फाइल खुलेन (${music.error.code})। इन्टरनेट जाँच्नुहोस्।`);});
  $('drone-toggle').addEventListener('click',()=>{if(playing)stopMusic();else startMusic();});
  $('music-style').addEventListener('change',()=>{if(playing)startMusic();});
  $('drone-key').addEventListener('change',tune);
  $('drone-volume').addEventListener('input',volume);
  // iPhones fix this at 1 and leave the level to the side buttons, so the slider would do nothing.
  music.volume=0.5; if(music.volume!==0.5) $('volume-row').hidden=true;
  volume();

  // Copy the music straight into a recording, without passing through the microphone.
  async function musicFor(target){
    const file=await (await fetch(FILES[$('music-style').value])).arrayBuffer();
    const node=ctx.createBufferSource(), gain=ctx.createGain();
    node.buffer=await ctx.decodeAudioData(file);node.loop=true;
    node.playbackRate.value=Number($('drone-key').value)/RECORDED_SA;
    gain.gain.value=Number($('drone-volume').value)/100;
    node.connect(gain);gain.connect(target);
    return node;
  }
  function cleanup(){if(source){source.disconnect();source=null;}if(musicNode){try{musicNode.stop();}catch{} musicNode.disconnect();musicNode=null;}if(destination){destination.stream.getTracks().forEach(t=>t.stop());destination=null;}if(mic){mic.getTracks().forEach(t=>t.stop());mic=null;}}
  function reset(){recording=false;pending=false;$('btn-record').disabled=false;$('btn-record').classList.remove('recording');$('btn-record').textContent='स्वर रेकर्ड गर्नुहोस्';$('mix-drone').disabled=false;}
  async function toggleRecording(){
    if(pending)return;
    if(recording){pending=true;$('btn-record').disabled=true;recorder.stop();return;}
    pending=true;$('btn-record').disabled=true;
    const session=pageSession;
    try{
      if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder)throw Error('Microphone recording requires a supported HTTPS browser');
      const include=$('mix-drone').checked;
      if(include){
        ctx??=new (window.AudioContext||window.webkitAudioContext)();
        if(ctx.state!=='running')await ctx.resume();
      }
      const microphone=await navigator.mediaDevices.getUserMedia({audio:true});
      if(session!==pageSession){microphone.getTracks().forEach(track=>track.stop());return;}
      mic=microphone;
      let stream=mic;
      if(include){destination=ctx.createMediaStreamDestination();source=ctx.createMediaStreamSource(mic);source.connect(destination);musicNode=await musicFor(destination);musicNode.start();stream=destination.stream;}
      const chunks=[];recorder=new MediaRecorder(stream);
      recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
      recorder.onerror=()=>{if(session!==pageSession)return;cleanup();reset();status('रेकर्डिङ असफल भयो।');};
      recorder.onstop=()=>{if(session!==pageSession)return;const type=recorder.mimeType||chunks[0]?.type||'application/octet-stream';const blob=new Blob(chunks,{type});cleanup();reset();if(!blob.size){status('रेकर्डिङ खाली छ।');return;}if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(blob);$('audio-player').src=url;$('audio-player').style.display='block';const save=$('save-chant');save.href=url;save.download='gita-chant-'+new Date().toISOString().replace(/[:.]/g,'-')+'.'+(type.includes('mp4')?'m4a':type.includes('ogg')?'ogg':type.includes('webm')?'webm':'audio');save.hidden=false;status('रेकर्डिङ तयार छ — सुन्नुहोस् वा सुरक्षित गर्नुहोस्।');};
      $('audio-player').pause();recorder.start();recording=true;pending=false;$('btn-record').disabled=false;$('btn-record').classList.add('recording');$('btn-record').textContent='■ रोक्नुहोस्';$('mix-drone').disabled=true;status('रेकर्ड हुँदैछ…');
    }catch(e){if(session!==pageSession)return;cleanup();reset();status('रेकर्डिङ सुरु भएन: '+e.message);}
  }
  window.chantStudio={toggleRecording,startMusic,stopMusic,musicOn:()=>playing};
  window.addEventListener('pagehide',()=>{
    pageSession++;
    stopMusic();
    if(recording&&recorder.state!=='inactive')recorder.stop();
    cleanup();
    reset();
  });
})();
