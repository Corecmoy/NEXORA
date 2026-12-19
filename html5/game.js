(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const menu=$("menu"), game=$("game"), gallery=$("gallery"), canvas=$("scene"), ctx=canvas.getContext("2d");
  const state={started:false,minute:0,psychosis:8,fatigue:10,flashlight:false,task:0,location:"ОФИС ОХРАНЫ",visited:["ОФИС ОХРАНЫ"],camera:"ОФИС ОХРАНЫ",message:"Тихо. Слишком тихо.",lastTick:0};
  const tasks=[
    {text:"Проверь журнал смены.",done:"Журнал смены проверен."},
    {text:"Осмотри щиток у двери.",done:"Щиток осмотрен. Питание в норме."},
    {text:"Проверь камеры наблюдения.",done:"Камеры проверены. Пока всё спокойно."},
    {text:"Вернись в офис охраны.",done:"Ты вернулся в офис. Смена продолжается."}
  ];
  const rooms=["ОФИС ОХРАНЫ","РЕСЕПШЕН","ГЛАВНЫЙ КОРИДОР","АДМИНИСТРАЦИЯ","КОМНАТА ПЕРСОНАЛА","СТОЛОВАЯ","КУХНЯ","СКЛАД","МАСТЕРСКАЯ","ЗАКУЛИСЬЕ","СЦЕНА","ЗАЛ МЕРОПРИЯТИЙ","ПОСТ ОХРАНЫ","АРХИВ","САНУЗЕЛ","ПАРК"];
  function show(which){menu.classList.toggle("hidden",which!=="menu");game.classList.toggle("hidden",which!=="game");gallery.classList.toggle("hidden",which!=="gallery");}
  function save(){localStorage.setItem("pererabotka-html5-save",JSON.stringify({minute:state.minute,psychosis:state.psychosis,fatigue:state.fatigue,task:state.task,location:state.location,visited:state.visited}));}
  function load(){try{const d=JSON.parse(localStorage.getItem("pererabotka-html5-save")||"null");if(!d)return false;Object.assign(state,d);return true;}catch(_){return false;}}
  function start(fresh){if(fresh){state.minute=0;state.psychosis=8;state.fatigue=10;state.task=0;state.location=rooms[0];state.visited=[rooms[0]];}state.started=true;state.lastTick=Date.now();$("objective").textContent=tasks[state.task]?.text||"Доживи до конца смены.";show("game");draw();updateHud();}
  function updateHud(){$("clock").textContent=String(Math.floor(state.minute/60)).padStart(2,"0")+":"+String(state.minute%60).padStart(2,"0");$("location-name").textContent=state.location;$("psychosis-fill").style.width=Math.min(100,state.psychosis)+"%";$("fatigue-fill").style.width=Math.min(100,state.fatigue)+"%";$("objective").textContent=tasks[state.task]?.text||"Доживи до конца смены.";$("scene-caption").textContent=state.message;}
  function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h);}
  function text(t,x,y,size,color="#d8d0bd"){ctx.fillStyle=color;ctx.font="bold "+size+"px monospace";ctx.fillText(t,x,y);}
  function draw(){const w=canvas.width,h=canvas.height;rect(0,0,w,h,"#080c10");
    const grad=ctx.createLinearGradient(0,0,0,h);grad.addColorStop(0,"#202a30");grad.addColorStop(.58,"#11191e");grad.addColorStop(1,"#070a0d");ctx.fillStyle=grad;ctx.fillRect(0,0,w,h);
    // Back wall and ceiling panels
    rect(0,0,w,52,"#0b1116");for(let x=0;x<w;x+=120)rect(x,0,2,52,"#202a30");
    rect(80,80,800,300,"#182127");rect(90,90,780,280,"#202b31");
    // fluorescent lights
    rect(300,54,360,9,"#a8a38b");rect(310,57,340,3,"#e1d8b7");
    // rear windows / monitors
    for(let i=0;i<3;i++){rect(145+i*225,130,180,118,"#05090d");rect(151+i*225,136,168,106,"#16262a");text("CAM 0"+(i+1),160+i*225,157,12,"#8ea69b");for(let j=0;j<4;j++)rect(160+i*225,174+j*13,130,2,"#293a3b");}
    // desk
    rect(75,340,810,34,"#513a2b");rect(90,374,780,18,"#2b211b");rect(130,300,150,38,"#090d10");rect(140,306,130,24,"#26343a");text("SHIFT LOG",153,323,11,"#a5b7a9");
    rect(680,292,92,48,"#0b1116");rect(688,299,76,34,"#35464a");
    // foreground floor perspective
    ctx.fillStyle="#151a1d";ctx.beginPath();ctx.moveTo(0,390);ctx.lineTo(w,390);ctx.lineTo(w,h);ctx.lineTo(0,h);ctx.fill();
    for(let i=0;i<7;i++){ctx.strokeStyle="#252d30";ctx.beginPath();ctx.moveTo(w/2,390);ctx.lineTo(i*w/6, h);ctx.stroke();}
    // flashlight cone
    if(state.flashlight){ctx.fillStyle="#d6d1a0";ctx.globalAlpha=.12;ctx.beginPath();ctx.moveTo(480,390);ctx.lineTo(260,90);ctx.lineTo(700,90);ctx.closePath();ctx.fill();ctx.globalAlpha=1;}
    // film grain
    for(let i=0;i<150;i++){const x=(i*137)%w,y=(i*71)%h;rect(x,y,2,2,"#ffffff0a");}
    if(state.location!=="ОФИС ОХРАНЫ"){rect(0,0,w,h,"#0008");text(state.location,40,80,26);text("ЗОНА ОСМОТРА",40,112,13,"#b58b61");text("Используй кнопку «Осмотреть», чтобы выполнить действие.",40,440,14);}
    if(state.minute<2&&state.location==="ОФИС ОХРАНЫ"){text("НОЧЬ 01",42,465,18,"#c18a5c");}
  }
  function overlay(html){$("overlay-content").innerHTML=html;$("overlay").classList.remove("hidden");}
  function close(){ $("overlay").classList.add("hidden"); }
  function tablet(){overlay('<h2>Планшет наблюдения</h2><p class="muted">Камеры и переходы между доступными помещениями.</p><div class="map-grid">'+rooms.map((r,i)=>'<div class="map-cell"><button data-room="'+i+'" class="'+(r===state.location?'current':'')+'">КАМ '+String(i+1).padStart(2,"0")+'<br>'+r+'</button><button class="move-button" data-move="'+i+'" '+(r===state.location?'disabled':'')+'>ПЕРЕЙТИ</button></div>').join("")+'</div><div class="camera-view" id="camera-view">КАМЕРА · '+state.camera+'<br><br>СИГНАЛ СТАБИЛЕН<br>ДВИЖЕНИЕ НЕ ОБНАРУЖЕНО</div>');document.querySelectorAll("[data-room]").forEach(b=>b.addEventListener("click",()=>{state.camera=rooms[Number(b.dataset.room)];$("camera-view").innerHTML="КАМЕРА · "+state.camera+"<br><br>СИГНАЛ СТАБИЛЕН<br>ДВИЖЕНИЕ НЕ ОБНАРУЖЕНО";}));document.querySelectorAll("[data-move]").forEach(b=>b.addEventListener("click",()=>{state.location=rooms[Number(b.dataset.move)];if(!state.visited.includes(state.location))state.visited.push(state.location);state.minute+=3;state.fatigue=Math.min(100,state.fatigue+2);state.message="Ты переместился: "+state.location+".";close();draw();updateHud();save();}));}
  function interact(){if(state.location==="ОФИС ОХРАНЫ"&&state.task===0){completeTask();return;}if(state.task===1&&state.location==="АДМИНИСТРАЦИЯ"){completeTask();return;}if(state.task===2){completeTask();return;}if(state.task===3&&state.location==="ОФИС ОХРАНЫ"){completeTask();return;}state.message="Ты внимательно осмотрел помещение. Ничего необычного.";state.minute+=2;state.fatigue=Math.min(100,state.fatigue+1);draw();updateHud();save();}
  function completeTask(){const t=tasks[state.task];state.message=t.done;state.task++;state.minute+=5;state.psychosis=Math.min(100,state.psychosis+2);$("objective").textContent=tasks[state.task]?.text||"Доживи до конца смены.";draw();updateHud();save();}
  function action(name){if(name==="tablet"){tablet();return;}if(name==="flashlight"){state.flashlight=!state.flashlight;state.message=state.flashlight?"Фонарь включён.":"Фонарь выключен.";draw();updateHud();return;}if(name==="interact"){interact();return;}if(name==="rest"){state.fatigue=Math.max(0,state.fatigue-12);state.psychosis=Math.max(0,state.psychosis-4);state.minute+=3;state.message="Ты немного перевёл дыхание.";draw();updateHud();save();}}
  document.querySelectorAll("[data-action]").forEach(b=>b.addEventListener("click",()=>action(b.dataset.action)));
  $("new-game").addEventListener("click",()=>start(true));$("continue-game").addEventListener("click",()=>start(false));$("open-gallery").addEventListener("click",()=>show("gallery"));$("back-menu").addEventListener("click",()=>show("menu"));$("close-overlay").addEventListener("click",close);
  $("continue-game").disabled=!localStorage.getItem("pererabotka-html5-save");
  setInterval(()=>{if(!state.started||!$("overlay").classList.contains("hidden"))return;state.minute++;state.fatigue=Math.min(100,state.fatigue+.12);if(state.minute%12===0)state.psychosis=Math.min(100,state.psychosis+.5);if(state.minute>=360){state.minute=360;state.message="Смена окончена. Конец первой ночи.";state.started=false;}updateHud();if(state.minute%5===0)save();},1000);
  // Room movement is intentionally constrained to the 16 authored locations.
  document.addEventListener("keydown",e=>{if(e.key==="Escape")close();if(e.key.toLowerCase()==="f")action("flashlight");if(e.key.toLowerCase()==="m")tablet();});
  if(load())$("continue-game").disabled=false;
})();