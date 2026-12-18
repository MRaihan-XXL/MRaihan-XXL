(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const canvas = $("comparison"), ctx = canvas.getContext("2d");
  const MAX_FILE_BYTES = 32 * 1024 * 1024;
  const MAX_EDGE = 4096, MAX_PIXELS = 16_000_000;
  let reference = null, candidate = null;
  let referenceName = "", candidateName = "";

  const weights = {
    identity:20, face_hair:15, costume:12, anatomy:15,
    palette:10, aura:12, depth:12, motion:4
  };

  function status(message) { $("preview-status").textContent = message; }
  function dimensions(image) { return {width:image.naturalWidth,height:image.naturalHeight}; }
  function fileInfo(image, name) {
    const d = dimensions(image);
    return name + " · " + d.width + " × " + d.height;
  }

  function loadLocalImage(file, which) {
    return new Promise((resolve) => {
      if (!file) return resolve(false);
      if (!/^image\/(png|webp|jpeg)$/.test(file.type)) {
        status("Choose a local PNG, WebP or JPEG image.");
        return resolve(false);
      }
      if (file.size > MAX_FILE_BYTES) {
        status("Image exceeds the 32 MB file-size limit.");
        return resolve(false);
      }
      const url = URL.createObjectURL(file);
      const image = new Image();
      image.onload = () => {
        const width = image.naturalWidth, height = image.naturalHeight;
        if (!width || !height || width > MAX_EDGE || height > MAX_EDGE || width * height > MAX_PIXELS) {
          URL.revokeObjectURL(url);
          status("Image dimensions exceed the 4096 px edge / 16 MP limit.");
          return resolve(false);
        }
        if (which === "reference") {
          if (reference && reference._objectUrl) URL.revokeObjectURL(reference._objectUrl);
          image._objectUrl = url; reference = image; referenceName = file.name;
          $("reference-info").textContent = fileInfo(image, file.name);
        } else {
          if (candidate && candidate._objectUrl) URL.revokeObjectURL(candidate._objectUrl);
          image._objectUrl = url; candidate = image; candidateName = file.name;
          $("candidate-info").textContent = fileInfo(image, file.name);
        }
        render();
        updateRubric();
        resolve(true);
      };
      image.onerror = () => {
        URL.revokeObjectURL(url);
        status("The selected image could not be decoded.");
        resolve(false);
      };
      image.src = url;
    });
  }

  $("reference-file").addEventListener("change", async (event) => {
    await loadLocalImage(event.target.files?.[0], "reference");
  });
  $("candidate-file").addEventListener("change", async (event) => {
    await loadLocalImage(event.target.files?.[0], "candidate");
  });

  function containRect(image, x, y, width, height, scale = 1, dx = 0, dy = 0) {
    const factor = Math.min(width / image.naturalWidth, height / image.naturalHeight) * scale;
    const w = image.naturalWidth * factor;
    const h = image.naturalHeight * factor;
    return {x:x+(width-w)/2+dx,y:y+(height-h)/2+dy,w,h};
  }

  function checker(target, x, y, w, h) {
    target.fillStyle = "#101827";
    target.fillRect(x,y,w,h);
    const tile = 24;
    for (let yy=y; yy<y+h; yy+=tile) {
      for (let xx=x; xx<x+w; xx+=tile) {
        if (((xx-x)/tile + (yy-y)/tile) % 2 === 0) {
          target.fillStyle = "#172236";
          target.fillRect(xx,yy,tile,tile);
        }
      }
    }
  }

  function framePanel(target, x, y, w, h, label) {
    target.save();
    target.strokeStyle = "#3a506d";
    target.lineWidth = 2;
    target.strokeRect(x,y,w,h);
    target.fillStyle = "#dceaff";
    target.font = "700 22px system-ui";
    target.fillText(label,x+16,y+32);
    target.restore();
  }

  function drawImageContained(target, image, box, scale=1, offsetX=0, offsetY=0, alpha=1) {
    const dx = box.w * offsetX / 100;
    const dy = box.h * offsetY / 100;
    const rect = containRect(image,box.x,box.y,box.w,box.h,scale,dx,dy);
    target.save();
    target.globalAlpha = alpha;
    target.drawImage(image,rect.x,rect.y,rect.w,rect.h);
    target.restore();
    return rect;
  }

  function renderSideBySide() {
    const margin=36, gap=24, panelY=70, panelH=760;
    const panelW=(canvas.width-margin*2-gap)/2;
    const left={x:margin,y:panelY,w:panelW,h:panelH};
    const right={x:margin+panelW+gap,y:panelY,w:panelW,h:panelH};
    checker(ctx,left.x,left.y,left.w,left.h);
    checker(ctx,right.x,right.y,right.w,right.h);
    if(reference) drawImageContained(ctx,reference,{x:left.x+10,y:left.y+45,w:left.w-20,h:left.h-55});
    if(candidate) drawImageContained(ctx,candidate,{x:right.x+10,y:right.y+45,w:right.w-20,h:right.h-55},Number($("scale").value)/100);
    framePanel(ctx,left.x,left.y,left.w,left.h,"REFERENCE · "+(referenceName||"not loaded"));
    framePanel(ctx,right.x,right.y,right.w,right.h,"CANDIDATE · "+(candidateName||"not loaded"));
  }

  function renderOverlay() {
    const box={x:80,y:70,w:1440,h:760};
    checker(ctx,box.x,box.y,box.w,box.h);
    if(reference) drawImageContained(ctx,reference,{x:box.x+12,y:box.y+45,w:box.w-24,h:box.h-55});
    if(candidate) drawImageContained(
      ctx,candidate,{x:box.x+12,y:box.y+45,w:box.w-24,h:box.h-55},
      Number($("scale").value)/100,
      Number($("offset-x").value),
      Number($("offset-y").value),
      Number($("blend").value)/100
    );
    framePanel(ctx,box.x,box.y,box.w,box.h,"OVERLAY · align landmarks before judging");
  }

  function renderDifference() {
    const box={x:80,y:70,w:1440,h:760};
    const referenceLayer=document.createElement("canvas");
    const candidateLayer=document.createElement("canvas");
    referenceLayer.width=candidateLayer.width=canvas.width;
    referenceLayer.height=candidateLayer.height=canvas.height;
    const a=referenceLayer.getContext("2d"), b=candidateLayer.getContext("2d");
    checker(a,box.x,box.y,box.w,box.h);
    checker(b,box.x,box.y,box.w,box.h);
    if(reference) drawImageContained(a,reference,{x:box.x+12,y:box.y+45,w:box.w-24,h:box.h-55});
    if(candidate) drawImageContained(
      b,candidate,{x:box.x+12,y:box.y+45,w:box.w-24,h:box.h-55},
      Number($("scale").value)/100,
      Number($("offset-x").value),
      Number($("offset-y").value)
    );
    const dataA=a.getImageData(0,0,canvas.width,canvas.height);
    const dataB=b.getImageData(0,0,canvas.width,canvas.height);
    const output=ctx.createImageData(canvas.width,canvas.height);
    for(let i=0;i<output.data.length;i+=4){
      const delta=(Math.abs(dataA.data[i]-dataB.data[i])+
        Math.abs(dataA.data[i+1]-dataB.data[i+1])+
        Math.abs(dataA.data[i+2]-dataB.data[i+2]))/3;
      const intensity=Math.min(255,delta*2.2);
      output.data[i]=Math.round(intensity);
      output.data[i+1]=Math.round(intensity*0.55);
      output.data[i+2]=Math.round(255-intensity*0.45);
      output.data[i+3]=255;
    }
    ctx.putImageData(output,0,0);
    framePanel(ctx,box.x,box.y,box.w,box.h,"DIFFERENCE MAP · alignment aid only, not a score");
  }

  function render() {
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.fillStyle="#090f19"; ctx.fillRect(0,0,canvas.width,canvas.height);
    const mode=$("view-mode").value;
    if(mode==="side") renderSideBySide();
    else if(mode==="overlay") renderOverlay();
    else renderDifference();
    $("blend-value").textContent=$("blend").value+"%";
    $("scale-value").textContent=$("scale").value+"%";
    $("x-value").textContent=$("offset-x").value+"%";
    $("y-value").textContent=$("offset-y").value+"%";
    $("export-preview").disabled=!(reference&&candidate);
    if(reference&&candidate) status("Both local images loaded · "+$("view-mode").selectedOptions[0].textContent);
    else status("Load a reference and a candidate image to begin.");
  }

  for(const id of ["view-mode","blend","scale","offset-x","offset-y"]) {
    $(id).addEventListener("input",render);
    $(id).addEventListener("change",render);
  }
  $("reset-alignment").addEventListener("click",()=>{
    $("blend").value="50";$("scale").value="100";$("offset-x").value="0";$("offset-y").value="0";
    render();
  });

  function scoreData() {
    const ratings={};
    let total=0, completed=0;
    for(const [key,weight] of Object.entries(weights)){
      const raw=document.querySelector('[data-key="'+key+'"]').value;
      ratings[key]=raw===""?null:Number(raw);
      if(raw!==""){total+=weight*Number(raw)/5;completed++;}
    }
    const score=completed===Object.keys(weights).length?Number(total.toFixed(1)):null;
    const gates=[...document.querySelectorAll(".veto")].map((element)=>element.checked);
    const gatesPassed=gates.length>0&&gates.every(Boolean);
    return {ratings,score,completed,totalCriteria:Object.keys(weights).length,gatesPassed,gates};
  }

  function updateRubric() {
    const data=scoreData();
    $("score-value").textContent=data.score===null?"—":data.score.toFixed(1)+"/100";
    $("score-state").textContent=data.score===null?
      data.completed+"/"+data.totalCriteria+" rated":
      (data.score>=98&&data.gatesPassed?"98% target · gates passed":"Human score · review required");
    $("export-report").disabled=!(reference&&candidate&&data.score!==null);
  }

  document.querySelectorAll(".rubric-row select,.veto").forEach((element)=>{
    element.addEventListener("change",updateRubric);
  });
  $("reset-rubric").addEventListener("click",()=>{
    document.querySelectorAll(".rubric-row select").forEach((element)=>element.value="");
    document.querySelectorAll(".veto").forEach((element)=>element.checked=false);
    updateRubric();
  });

  function saveBlob(blob,name){
    const url=URL.createObjectURL(blob);
    const link=document.createElement("a");
    link.href=url;link.download=name;document.body.append(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }

  $("export-preview").addEventListener("click",()=>{
    if(!reference||!candidate)return;
    canvas.toBlob((blob)=>blob?saveBlob(blob,"private-visual-comparison.png"):status("Comparison PNG export failed."),"image/png");
  });

  $("export-report").addEventListener("click",()=>{
    if(!reference||!candidate)return;
    const score=scoreData();
    const report={
      schema_version:1,
      report_type:"human_visual_review",
      generated_at:new Date().toISOString(),
      reference:{file:referenceName,...dimensions(reference),source_url:$("reference-url").value.trim()},
      candidate:{file:candidateName,...dimensions(candidate)},
      comparison:{
        mode:$("view-mode").value,
        blend_percent:Number($("blend").value),
        candidate_scale_percent:Number($("scale").value),
        offset_x_percent:Number($("offset-x").value),
        offset_y_percent:Number($("offset-y").value),
      },
      ratings:score.ratings,
      weights,
      weighted_human_score:score.score,
      critical_gates_passed:score.gatesPassed,
      critical_gates:score.gates,
      target_98_passed:Boolean(score.score!==null&&score.score>=98&&score.gatesPassed),
      publication_note:"A local human-review score only. This JSON is not an AI or objective pixel-similarity result. Do not publish the reference screenshot or comparison without the required permissions.",
      network_policy:"Images and calculations remain in this browser tab. The reference URL is recorded as text and is never fetched.",
    };
    saveBlob(new Blob([JSON.stringify(report,null,2)],{type:"application/json"}),"visual-reference-qa.json");
    status("Human QA report exported locally.");
  });

  updateRubric();
  render();
})();
