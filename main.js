const $=s=>document.querySelector(s);
const header=$('header'),nav=$('#nav'),menu=$('#menu'),root=document.documentElement;
function toggleMenu(show){menu.setAttribute('aria-expanded',show);header.classList.toggle('open',show)}
menu.onclick=()=>toggleMenu(!header.classList.contains('open'));
document.addEventListener('click',e=>{if(!menu.contains(e.target))toggleMenu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&header.classList.contains('open')){toggleMenu(false);menu.focus()}});
document.addEventListener('focusin',e=>{if(!header.contains(e.target))toggleMenu(false)});
function themeLabel(){$('#theme').setAttribute('aria-label','Switch to '+(root.dataset.theme==='dark'?'light':'dark')+' mode')}
themeLabel();
$('#theme').onclick=()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';themeLabel();try{localStorage.theme=root.dataset.theme}catch{}};
const sections=[...document.querySelectorAll('main section')];
function update(){
 header.classList.toggle('scrolled',scrollY>22);
 const active=sections.filter(s=>s.getBoundingClientRect().top<innerHeight*.33).pop()||sections[0];
 for(const a of nav.children){if(a.hash==='#'+active.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')}
}
addEventListener('scroll',update,{passive:true});addEventListener('resize',update);update();
const info=[
 ['Multi-channel sEMG · In progress','How can a patient communicate if finger movement is difficult to see? I’m exploring whether electrical activity in the forearm can reveal which finger a patient intends to move.',[
 'I’m designing a multi-channel surface electromyography (sEMG) circuit to capture activity from several muscles.',
 'Instrumentation amplifiers boost the weak signals. Bandpass and notch filters reduce unwanted frequencies and power-line noise.',
 'In Python, I’m extracting root mean square, mean absolute value and waveform length as inputs to a finger-intent classifier.'],'sEMG · Analog filters · Python'],
 ['Embedded systems & IoT','The goal was to make local environmental changes visible remotely while limiting the power consumed by a sensor node.',[
 'I integrated sensor APIs with an ESP32 to collect temperature, humidity and air quality readings.',
 'I used MQTT to send readings to the cloud and designed a dashboard to display the data over time.',
 'I configured sleep cycles to reduce power use between readings.'],'ESP32 · MQTT · Sensor integration'],
 ['Digital system design','A simple way to detect motion is to look at what changes between frames. I implemented this comparison in hardware using synthesizable Verilog.',[
 'The comparator computes the difference between corresponding pixels in sequential frames.',
 'I simulated a testbench in ModelSim and inspected the output waveforms for correctness and timing.',
 'I synthesized the design for an FPGA, focusing on gate count and delays along the critical path.'],'Verilog HDL · ModelSim · FPGA']
];
const dlg=$('dialog');
document.querySelectorAll('[data-id]').forEach(btn=>{btn.setAttribute('aria-label','Project details for '+btn.parentElement.querySelector('h3').textContent);btn.onclick=()=>{
 const [tag,copy,items,skills]=info[btn.dataset.id];
 $('#detail').innerHTML='<span class="label">'+tag+'</span><h2 id="project-title">'+btn.parentElement.querySelector('h3').textContent+'</h2><p>'+copy+'</p><ul>'+items.map(t=>'<li>'+t+'</li>').join('')+'</ul><strong>'+skills+'</strong>';dlg.showModal();dlg.scrollTop=0;
}});
$('#dismiss').onclick=()=>dlg.close();
dlg.onclick=e=>{if(e.target===dlg){const r=dlg.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dlg.close()}};
