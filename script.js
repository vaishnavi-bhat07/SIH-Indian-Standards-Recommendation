const standards=[
{id:"IS 16107:2023",title:"LED modules for general lighting",scope:"Performance requirements for LED modules and luminaires",cat:"Electrical",status:"Current"},
{id:"IS 10322 (Part 5/Sec 6):2013",title:"Luminaires — Part 5/Sec 6",scope:"Particular requirements for road and street lighting",cat:"Electrical",status:"Current"},
{id:"IS 302-1:2024",title:"Safety of household and similar electrical appliances",scope:"General requirements for electrical safety",cat:"Safety",status:"Current"},
{id:"IS 16107:2012",title:"LED modules for general lighting",scope:"Earlier performance requirements; superseded",cat:"Electrical",status:"Outdated"},
{id:"IS 3646:1992",title:"Code of practice for interior illumination",scope:"Recommendations for lighting levels and design",cat:"Construction",status:"Current"},
{id:"IS 1944:1970",title:"Code of practice for lighting of public thoroughfares",scope:"Lighting of public roads and thoroughfares",cat:"Construction",status:"Current"},
{id:"IS 15885:2011",title:"Self-ballasted LED lamps",scope:"Safety and performance requirements",cat:"Electrical",status:"Current"},
{id:"IS 6249:2020",title:"Electrical safety requirements",scope:"General electrical equipment safety provisions",cat:"Safety",status:"Current"}];
let saved=JSON.parse(localStorage.getItem("savedStandards")||'["IS 16107:2023","IS 10322 (Part 5/Sec 6):2013","IS 15885:2011","IS 1944:1970"]');
let history=JSON.parse(localStorage.getItem("searchHistory")||"[]");
let reports=JSON.parse(localStorage.getItem("reports")||"[]");
let compare=[]; let signup=false;

function $(id){return document.getElementById(id)}
function toast(msg){$("toast").textContent=msg;$("toast").classList.add("show");setTimeout(()=>$("toast").classList.remove("show"),2200)}
function showToast(m){toast(m)}
function showPage(page){
 document.querySelectorAll(".page").forEach(p=>p.classList.remove("active"));
 $("page-"+page).classList.add("active");
 document.querySelectorAll(".nav-item").forEach(n=>n.classList.toggle("active",n.dataset.page===page));
 $("crumb").textContent=page==="requirement"?"Requirement Input":page==="search"?"Search Standards":page[0].toUpperCase()+page.slice(1);
 document.querySelector(".sidebar").classList.remove("open");
 if(page==="search")renderStandards(); if(page==="history")renderHistory(); if(page==="saved")renderSaved(); if(page==="reports")renderReports(); if(page==="compare")renderCompare();
}
function renderRecent(){
 const el=$("recentList"); const items=history.length?history.slice(0,4):[
 ["LED street lighting for municipal roads","2 min ago","94%"],["Industrial safety helmets","Yesterday","91%"],["Cement for infrastructure project","2 days ago","88%"],["Electrical control panels","5 days ago","86%"]];
 el.innerHTML=items.map(x=>`<div class="recent-row"><div class="doc-icon">⌕</div><div><b>${x[0]}</b><small>${x[1]}</small></div><span class="match">${x[2]}</span></div>`).join("");
}
function renderSavedPreview(){ $("savedPreview").innerHTML=saved.slice(0,4).map(id=>{let s=standards.find(x=>x.id===id)||{id,title:"Standard"};return `<div class="saved-row"><div class="doc-icon">IS</div><div><b>${s.id}</b><small>${s.title}</small></div><button class="star saved" onclick="toggleSave('${s.id}')">★</button></div>`}).join("")}
function renderStandards(list=standards){$("resultCount").textContent=list.length;$("standardsTable").innerHTML=list.map(s=>`<div class="standard-row"><b>${s.id}</b><span class="scope">${s.title}</span><span>${s.status}</span><button class="star ${saved.includes(s.id)?"saved":""}" onclick="toggleSave('${s.id}')">${saved.includes(s.id)?"★":"☆"}</button></div>`).join("")}
function filterStandards(){let q=$("standardSearch").value.toLowerCase();renderStandards(standards.filter(s=>(s.id+" "+s.title+" "+s.scope+" "+s.cat).toLowerCase().includes(q)))}
function toggleSave(id){saved=saved.includes(id)?saved.filter(x=>x!==id):[...saved,id];localStorage.setItem("savedStandards",JSON.stringify(saved));renderStandards();renderSavedPreview();renderSaved();$("statSaved").textContent=saved.length;toast(saved.includes(id)?"Standard saved":"Removed from saved")}
function renderSaved(){ $("savedGrid").innerHTML=saved.map(id=>{let s=standards.find(x=>x.id===id);return `<div class="saved-card"><div class="top"><span class="tag">${s?.cat||"STANDARD"}</span><button class="star saved" onclick="toggleSave('${id}')">★</button></div><h3>${id}</h3><p>${s?.title||""}<br>${s?.scope||""}</p><button class="text-btn" onclick="showPage('compare')">Add to compare →</button></div>`}).join("")||`<div class="panel"><p class="muted">No saved standards yet. Search the database and bookmark a standard.</p></div>`}
function renderHistory(){ $("historyList").innerHTML=(history.length?history:["LED street lighting for municipal roads","Industrial safety helmets"]).map((x,i)=>{let a=Array.isArray(x)?x:[x,"Previous search","—"];return `<div class="history-row"><div class="doc-icon">⌕</div><div style="flex:1"><b>${a[0]}</b><small>${a[1]}</small></div><span class="match">${a[2]}</span><button class="text-btn" onclick="showPage('requirement');$('requirementText').value='${String(a[0]).replace(/'/g,"\\'")}'">Analyze →</button></div>`}).join("")}
function clearHistory(){history=[];localStorage.removeItem("searchHistory");renderHistory();renderRecent();toast("Search history cleared")}
function renderReports(){$("reportsList").innerHTML=(reports.length?reports:[["Procurement compliance report","Today","PDF"],["LED standards recommendation","Yesterday","PDF"],["Electrical procurement review","12 Aug 2026","PDF"]]).map(r=>`<div class="report-row"><div class="doc-icon">▤</div><div style="flex:1"><b>${r[0]}</b><small>${r[1]}</small></div><span class="status">${r[2]}</span><button class="text-btn" onclick="downloadReport('${r[0]}')">View / download</button></div>`).join("")}
function downloadReport(name){const text=`StandardsAI Procurement Report\n\nReport: ${name}\nGenerated: ${new Date().toLocaleString()}\n\nRecommended standards:\n- IS 16107:2023 — LED modules for general lighting\n- IS 10322 (Part 5/Sec 6):2013 — Road and street lighting\n- IS 15885:2011 — Self-ballasted LED lamps\n\nNote: This prototype report is generated from the demo recommendation engine.`;const blob=new Blob([text],{type:"text/plain"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=name.replace(/\W+/g,"_")+".txt";a.click();URL.revokeObjectURL(url)}
function generateReport(){let name="Procurement compliance report";reports.unshift([name,new Date().toLocaleDateString(),"PDF"]);localStorage.setItem("reports",JSON.stringify(reports));renderReports();$("statReports").textContent=reports.length;toast("Report generated successfully")}
function renderCompare(){let el=$("compareChoices");el.innerHTML=standards.slice(0,7).map(s=>`<label class="compare-choice"><input type="checkbox" ${compare.includes(s.id)?"checked":""} onchange="changeCompare('${s.id}',this.checked)"> ${s.id}</label>`).join("");$("compareCount").textContent=`${compare.length} / 3 selected`;if(compare.length>=2){$("compareResult").classList.remove("hidden");$("compareResult").innerHTML=`<div class="panel-head"><div><h3>Comparison</h3><p>Side-by-side requirements</p></div></div><table class="compare-table"><tr><th>Attribute</th>${compare.map(x=>`<th>${x}</th>`).join("")}</tr><tr><td>Title</td>${compare.map(x=>`<td>${standards.find(s=>s.id===x)?.title||""}</td>`).join("")}</tr><tr><td>Category</td>${compare.map(x=>`<td>${standards.find(s=>s.id===x)?.cat||""}</td>`).join("")}</tr><tr><td>Status</td>${compare.map(x=>`<td>${standards.find(s=>s.id===x)?.status||""}</td>`).join("")}</tr><tr><td>Scope</td>${compare.map(x=>`<td>${standards.find(s=>s.id===x)?.scope||""}</td>`).join("")}</tr></table>`}else $("compareResult").classList.add("hidden")}
function changeCompare(id,on){if(on){if(compare.length>=3){toast("You can compare up to 3 standards");renderCompare();return}compare.push(id)}else compare=compare.filter(x=>x!==id);renderCompare()}
function runAnalysis(){
 const text=$("requirementText").value.trim();if(!text){toast("Please enter a procurement requirement");return}
 $("processIdle").classList.add("hidden");$("processActive").classList.remove("hidden");$("analysisResults").classList.add("hidden");
 let stages=[["Reading requirement...","Understanding your procurement request",25],["Extracting specifications...","Finding product attributes and constraints",50],["Matching standards...","Comparing against the standards database",75],["Checking revisions...","Validating current and superseded standards",100]];
 let i=0;function next(){let x=stages[i];$("processTitle").textContent=x[0];$("processSub").textContent=x[1];$("progressBar").style.width=x[2]+"%";for(let j=1;j<=4;j++)$("p"+j).classList.toggle("done",j<=i+1);i++;if(i<stages.length)setTimeout(next,600);else setTimeout(finishAnalysis,500)}next();
}
function finishAnalysis(){
 $("analysisResults").classList.remove("hidden");let t=$("requirementText").value.toLowerCase();
 let product=t.includes("helmet")?"Industrial Safety Helmet":t.includes("cement")?"Cement / Construction Material":t.includes("panel")?"Electrical Control Panel":"LED Street Light";$("detectedProduct").textContent=product;
 let specs=product==="LED Street Light"?[["Wattage","90 W"],["Ingress protection","IP66"],["Efficacy","120 lm/W"],["Warranty","5 years"],["Application","Road lighting"],["Quantity","500 units"]]:[["Product","Specified"],["Application","Procurement"],["Quantity","As entered"],["Safety","Required"],["Quality","Required"],["Compliance","IS standards"]];
 $("specs").innerHTML=specs.map(x=>`<div class="spec"><small>${x[0]}</small><b>${x[1]}</b></div>`).join("");
 let rec=[["IS 16107:2023","LED modules for general lighting","94%","High"],["IS 10322 (Part 5/Sec 6):2013","Road and street lighting","91%","High"],["IS 15885:2011","Self-ballasted LED lamps","86%","Good"],["IS 1944:1970","Public thoroughfare lighting","79%","Good"]];
 $("recommendationList").innerHTML=rec.map((r,i)=>`<div class="recommendation"><div class="rank">0${i+1}</div><div><b>${r[0]}</b><small>${r[1]}</small></div><div><div class="bar"><i style="width:${r[2]}"></i></div><small>${r[2]} match</small></div><div class="confidence">${r[3]}<small> confidence</small></div></div>`).join("");
 let short=text.length>55?text.slice(0,55)+"…":text;history.unshift([short,"Just now","94%"]);history=history.slice(0,20);localStorage.setItem("searchHistory",JSON.stringify(history));$("statSearches").textContent=12+history.length;renderRecent();toast("AI analysis completed");
}
function saveProfile(){let n=$("profileNameInput").value||"Demo User",e=$("profileEmailInput").value||"demo@example.com";localStorage.setItem("profile",JSON.stringify({n,e}));updateUser();toast("Profile saved")}
function updateUser(){let p=JSON.parse(localStorage.getItem("profile")||'{"n":"Demo User","e":"demo@example.com"}');$("helloName").textContent=p.n.split(" ")[0];$("topUser").textContent=p.n;$("sideUser").textContent=p.n;$("sideEmail").textContent=p.e;$("profileName").textContent=p.n;$("profileEmail").textContent=p.e;$("profileNameInput").value=p.n;$("profileEmailInput").value=p.e}
function logout(){localStorage.removeItem("loggedIn");openAuth(false);toast("Logged out")}
function openAuth(isSignup=false){signup=isSignup;$("authModal").classList.remove("hidden");$("nameField").classList.toggle("hidden",!signup);$("authTitle").textContent=signup?"Create your account":"Welcome back";$("authSubtitle").textContent=signup?"Start using AI-powered standards discovery.":"Sign in to your StandardsAI workspace.";$("authSwitch").innerHTML=signup?'Already have an account? <a href="#" onclick="toggleAuth(event)">Sign in</a>':'New here? <a href="#" onclick="toggleAuth(event)">Create an account</a>'}
function closeAuth(){$("authModal").classList.add("hidden")}
function toggleAuth(e){e.preventDefault();openAuth(!signup)}
$("authForm").addEventListener("submit",e=>{e.preventDefault();localStorage.setItem("loggedIn","1");if(signup&&$("authName").value){let n=$("authName").value;localStorage.setItem("profile",JSON.stringify({n,e:$("authEmail").value}))}closeAuth();updateUser();toast(signup?"Account created!":"Welcome back!")});
$("requirementText").addEventListener("input",e=>$("charCount").textContent=e.target.value.length+" / 5000");
document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();showPage("search");$("standardSearch").focus()}});
(function init(){updateUser();renderRecent();renderSavedPreview();renderStandards();renderSaved();renderReports();renderCompare();if(!localStorage.getItem("loggedIn"))setTimeout(()=>openAuth(false),700)})();
