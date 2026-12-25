"""Local browser interface for the PyInchant notebook."""

from __future__ import annotations

import json
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from pyinchant.runtime.notebook import Notebook, NotebookCell


_PAGE = r"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#f7f7fb"><title>PyInchant Notebook</title>
<style>
:root{color-scheme:light;--bg:#f7f7fb;--paper:#fff;--ink:#20202a;--muted:#77788a;--line:#e8e7ef;--purple:#7651d6;--purple2:#6540c4;--soft:#f0ebff;--red:#c34252}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}button,textarea{font:inherit}button{cursor:pointer}
.topbar{height:66px;background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;padding:0 26px;gap:18px;position:sticky;top:0;z-index:5}
.brand{display:flex;align-items:center;gap:11px;font-weight:750;font-size:16px;white-space:nowrap}.logo{width:38px;height:38px;flex:0 0 38px;border-radius:11px;background:#f4efff;display:grid;place-items:center;overflow:hidden;box-shadow:0 4px 12px #7651d622}.logo img{display:block;width:100%;height:100%;object-fit:contain}.brand small{display:block;color:#9a96a8;font-size:10px;font-weight:650;letter-spacing:1.6px;line-height:1.1;margin-top:1px}
.file-name{color:#626173;border-left:1px solid var(--line);padding-left:18px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:300px}.actions{margin-left:auto;display:flex;align-items:center;gap:8px}.btn{border:1px solid var(--line);background:#fff;color:#464454;border-radius:9px;padding:8px 12px;font-weight:650;display:inline-flex;align-items:center;gap:7px;transition:.15s}.btn:hover{border-color:#c9b9f4;background:#faf8ff}.btn.primary{background:var(--purple);border-color:var(--purple);color:white}.btn.primary:hover{background:var(--purple2)}.btn.ghost{border-color:transparent;background:transparent}.btn.danger{color:var(--red)}.status{font-size:12px;color:var(--muted);display:flex;align-items:center;gap:7px;margin-right:8px}.dot{width:7px;height:7px;border-radius:50%;background:#20a36f}
.layout{max-width:1120px;margin:0 auto;padding:36px 30px 90px}.intro{margin:2px 0 25px}.eyebrow{font-size:11px;letter-spacing:1.8px;color:var(--purple);font-weight:800;text-transform:uppercase}.intro h1{font-size:27px;letter-spacing:-.7px;margin:5px 0 3px}.intro p{margin:0;color:var(--muted);font-size:13px}.toolbar{display:flex;gap:8px;align-items:center;margin:0 0 17px}.toolbar .spacer{flex:1}.hint{font-size:12px;color:#9693a2}
.cells{display:flex;flex-direction:column;gap:14px}.cell{background:var(--paper);border:1px solid var(--line);border-radius:13px;overflow:hidden;box-shadow:0 2px 7px #27203b08}.cell:focus-within{border-color:#c9b9f4;box-shadow:0 0 0 3px #7651d610}.cell-head{height:43px;display:flex;align-items:center;padding:0 13px;border-bottom:1px solid #f0eff4;gap:10px}.count{font:600 11px ui-monospace,Consolas,monospace;color:#9995a7;min-width:49px}.cell-kind{font-size:11px;color:#8b8798;font-weight:700;letter-spacing:.5px;text-transform:uppercase}.cell-head .spacer{flex:1}.editor-wrap{padding:12px 14px 13px}.editor{width:100%;min-height:70px;resize:vertical;border:0;outline:0;background:transparent;color:#242331;font:13px/1.7 "Cascadia Code",Consolas,monospace;tab-size:4;white-space:pre;overflow:auto}.editor-shell{position:relative;min-height:82px;overflow:hidden}.editor-shell .highlight,.editor-shell .editor{position:absolute;inset:0;width:100%;height:100%;margin:0;padding:0;border:0;font:13px/1.7 "Cascadia Code",Consolas,monospace;tab-size:4;white-space:pre;overflow:auto}.editor-shell .highlight{pointer-events:none;color:#242331;overflow:hidden}.editor-shell .editor{resize:none;outline:0;background:transparent;color:transparent;-webkit-text-fill-color:transparent;caret-color:#282433;z-index:2;selection-background-color:#b9a5f466}.editor-shell .editor::selection{background:#b9a5f466}.tok-keyword{color:#8a45c7;font-weight:650}.tok-builtin{color:#2563b8}.tok-string{color:#16835d}.tok-comment{color:#92909d;font-style:italic}.tok-number{color:#c06b25}.tok-function{color:#7651d6}.autocomplete{position:absolute;z-index:8;min-width:190px;max-width:290px;max-height:220px;overflow:auto;background:#fff;border:1px solid #ded8ed;border-radius:9px;box-shadow:0 10px 28px #28203b20;padding:5px}.suggestion{display:flex;align-items:center;justify-content:space-between;gap:14px;width:100%;border:0;background:transparent;text-align:left;padding:7px 9px;border-radius:6px;color:#33313e;font:12px ui-monospace,monospace}.suggestion.active,.suggestion:hover{background:#f1edfc}.suggestion small{color:#9893a4;font:10px system-ui}.editor-help{margin-top:5px;color:#aaa6b4;font-size:10px}.editor::placeholder{color:#b4b1bf}.run-row{display:flex;justify-content:flex-end;margin-top:7px}.run-cell{border:0;background:var(--soft);color:var(--purple2);border-radius:7px;padding:6px 11px;font-size:12px;font-weight:750}.run-cell:hover{background:#e8dfff}.run-cell:disabled{opacity:.55;cursor:wait}.output{border-top:1px solid #eeeef3;background:#fcfcfe;padding:12px 16px;white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.65 "Cascadia Code",Consolas,monospace;color:#353342}.output.error{color:#b83249;background:#fffafb}.output:empty{display:none}.markdown-source{width:100%;min-height:110px;resize:vertical;border:1px solid var(--line);border-radius:8px;padding:10px;font:13px/1.6 ui-monospace,monospace}.markdown-preview{padding:8px 4px 14px;color:#343141;overflow-wrap:anywhere}.markdown-preview h1,.markdown-preview h2,.markdown-preview h3{line-height:1.25;margin:18px 0 9px}.markdown-preview h1{font-size:26px}.markdown-preview h2{font-size:21px}.markdown-preview h3{font-size:17px}.markdown-preview p{margin:9px 0}.markdown-preview ul,.markdown-preview ol{padding-left:25px;margin:8px 0}.markdown-preview blockquote{margin:12px 0;padding:5px 13px;border-left:3px solid #b7a3ed;color:#777}.markdown-preview pre{padding:12px;background:#f4f2f8;border-radius:8px;overflow:auto}.markdown-preview code{font:12px ui-monospace,monospace;background:#f0edf5;padding:2px 4px;border-radius:4px}.markdown-preview pre code{padding:0;background:transparent}.markdown-preview a{color:var(--purple2);text-decoration:underline}.markdown-preview hr{border:0;border-top:1px solid var(--line);margin:16px 0}.markdown-actions{display:flex;justify-content:flex-end;gap:7px;margin-top:8px}.markdown-action{border:1px solid var(--line);background:#fff;border-radius:7px;padding:6px 10px;color:#554b70;font-size:12px;font-weight:650}.markdown-action.primary{background:var(--purple);border-color:var(--purple);color:white}
.empty{border:1px dashed #d9d4e5;background:#fff;border-radius:14px;padding:42px 20px;text-align:center}.empty-mark{margin:0 auto 13px;width:48px;height:48px;border-radius:15px;background:var(--soft);color:var(--purple);display:grid;place-items:center;font-size:24px}.empty h2{margin:0 0 6px;font-size:17px}.empty p{color:var(--muted);margin:0 auto 17px;max-width:430px;font-size:13px}.footer{margin-top:22px;text-align:center;color:#a09dac;font-size:11px}.toast{position:fixed;bottom:22px;left:50%;transform:translate(-50%,15px);opacity:0;pointer-events:none;background:#24222e;color:white;border-radius:10px;padding:10px 15px;box-shadow:0 8px 30px #0002;transition:.2s;z-index:20}.toast.show{opacity:1;transform:translate(-50%,0)}
@media(max-width:720px){.topbar{padding:0 13px;gap:10px}.file-name{display:none}.brand small{display:none}.actions{gap:4px}.btn{padding:8px 9px}.status{display:none}.layout{padding:25px 13px 65px}.intro h1{font-size:23px}.hint{display:none}}
.rich-output{font-family:Inter,ui-sans-serif,system-ui,sans-serif;white-space:normal;overflow-x:auto}.rich-output p{margin:5px 0}.rich-output table{border-collapse:collapse;min-width:260px;margin:5px 0}.rich-output th,.rich-output td{border:1px solid #dedbe7;padding:7px 11px;text-align:left}.rich-output th{background:#f1edfa;font-weight:700}.rich-output pre{white-space:pre-wrap;background:#f4f2f8;padding:10px;border-radius:7px}.rich-output code{font:12px ui-monospace,monospace;background:#f0edf5;padding:2px 4px;border-radius:4px}.rich-output blockquote{border-left:3px solid #b7a3ed;padding-left:12px;color:#777}</style></head>
<body>
<header class="topbar"><div class="brand"><div class="logo"><img src="/logo.svg" alt="PyInchant logo"></div><div>PyInchant<small>NOTEBOOK</small></div></div><div class="file-name" id="fileName">Untitled.ipynb</div><div class="actions"><div class="status"><span class="dot"></span><span id="statusText">Kernel ready</span></div><button class="btn" id="openBtn">↗ Open</button><button class="btn" id="saveBtn" title="Save (Ctrl+S)">↓ Save</button><button class="btn" id="saveAsBtn">Save as…</button><button class="btn primary" id="runAllBtn">▶ Run all</button></div></header>
<main class="layout"><section class="intro"><div class="eyebrow">Interactive Python environment</div><h1>Your notebook, your ideas.</h1><p>Write Python, run cells, inspect results and keep your work in an .ipynb file.</p></section>
<div class="toolbar"><button class="btn" id="addCodeBtn">＋ Code cell</button><button class="btn" id="addMarkdownBtn">＋ Markdown</button><span class="spacer"></span><span class="hint">Shift + Enter to run a cell</span><button class="btn ghost danger" id="resetBtn">↺ Reset kernel</button></div>
<section class="cells" id="cells"></section><div class="footer">PyInchant Notebook · Local kernel · Python execution stays on this computer</div></main><div class="toast" id="toast"></div>
<script>
const TOKEN = __TOKEN__;
const cellsEl=document.getElementById("cells"),fileNameEl=document.getElementById("fileName"),statusText=document.getElementById("statusText"),toastEl=document.getElementById("toast");
let notebookState={cells:[],execution_count:0,path:null},busy=false;
function toast(message){toastEl.textContent=message;toastEl.classList.add("show");setTimeout(()=>toastEl.classList.remove("show"),2400)}
function setStatus(message){statusText.textContent=message}
async function api(path,body){const options={method:body===undefined?"GET":"POST",headers:{"X-Pyinchant-Token":TOKEN}};if(body!==undefined){options.headers["Content-Type"]="application/json";options.body=JSON.stringify(body)}const response=await fetch(path,options);const data=await response.json();if(!response.ok)throw new Error(data.error||"Request failed");return data}
function makeOutput(output){if(output.output_type==="stream")return{text:output.text||"",error:output.name==="stderr"};if(output.output_type==="error")return{text:(output.traceback||[]).join(""),error:true};if(output.output_type==="execute_result"||output.output_type==="display_data"){const data=output.data||{};return{text:data["text/plain"]||"",html:data["text/html"]||"",error:false}}return{text:"",html:"",error:false}}
function safeNotebookHTML(source){
 const allowed=new Set(["P","BR","HR","STRONG","B","EM","I","U","S","DEL","CODE","PRE","H1","H2","H3","H4","H5","H6","UL","OL","LI","BLOCKQUOTE","TABLE","THEAD","TBODY","TFOOT","TR","TH","TD"]);
 const parsed=new DOMParser().parseFromString(source,"text/html");
 function copy(node){
  if(node.nodeType===Node.TEXT_NODE)return document.createTextNode(node.textContent||"");
  if(node.nodeType!==Node.ELEMENT_NODE)return document.createDocumentFragment();
  const tag=node.tagName;
  const children=[...node.childNodes].map(copy);
  if(!allowed.has(tag)){const fragment=document.createDocumentFragment();children.forEach(child=>fragment.appendChild(child));return fragment}
  const clean=document.createElement(tag.toLowerCase());
  children.forEach(child=>clean.appendChild(child));
  return clean;
 }
 const fragment=document.createDocumentFragment();
 [...parsed.body.childNodes].forEach(node=>fragment.appendChild(copy(node)));
 return fragment;
}

function renderInlineMarkdown(value){
 let text=escapeHtml(value);
 text=text.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,'<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
 text=text.replace(/\*\*(.+?)\*\*/g,"<strong>$1</strong>");
 text=text.replace(/__(.+?)__/g,"<strong>$1</strong>");
 text=text.replace(/\*(.+?)\*/g,"<em>$1</em>");
 text=text.replace(/_(.+?)_/g,"<em>$1</em>");
 text=text.replace(/`([^`]+)`/g,"<code>$1</code>");
 text=text.replace(/~~(.+?)~~/g,"<del>$1</del>");
 return text;
}
function renderMarkdown(source){
 const lines=source.replace(/\r\n?/g,"\n").split("\n");
 const html=[];let paragraph=[],listType=null,inCode=false,codeLines=[];
 const flushParagraph=()=>{if(paragraph.length){html.push("<p>"+paragraph.map(renderInlineMarkdown).join("<br>")+"</p>");paragraph=[]}};
 const closeList=()=>{if(listType){html.push("</"+listType+">");listType=null}};
 for(const line of lines){
  if(inCode){
   if(/^\s*```/.test(line)){html.push("<pre><code>"+escapeHtml(codeLines.join("\n"))+"</code></pre>");codeLines=[];inCode=false}
   else codeLines.push(line);
   continue;
  }
  if(/^\s*```/.test(line)){flushParagraph();closeList();inCode=true;continue}
  if(!line.trim()){flushParagraph();closeList();continue}
  const heading=line.match(/^\s{0,3}(#{1,6})\s+(.+)$/);
  if(heading){flushParagraph();closeList();const level=heading[1].length;html.push("<h"+level+">"+renderInlineMarkdown(heading[2])+"</h"+level+">");continue}
  if(/^\s{0,3}(---+|___+|\*\*\*+)\s*$/.test(line)){flushParagraph();closeList();html.push("<hr>");continue}
  const quote=line.match(/^\s{0,3}>\s?(.*)$/);
  if(quote){flushParagraph();closeList();html.push("<blockquote>"+renderInlineMarkdown(quote[1])+"</blockquote>");continue}
  const unordered=line.match(/^\s*[-*+]\s+(.+)$/),ordered=line.match(/^\s*\d+[.)]\s+(.+)$/);
  if(unordered||ordered){
   flushParagraph();const wanted=unordered?"ul":"ol";
   if(listType!==wanted){closeList();html.push("<"+wanted+">");listType=wanted}
   html.push("<li>"+renderInlineMarkdown((unordered||ordered)[1])+"</li>");continue;
  }
  closeList();paragraph.push(line);
 }
 flushParagraph();closeList();
 if(inCode)html.push("<pre><code>"+escapeHtml(codeLines.join("\n"))+"</code></pre>");
 return html.join("\n");
}
function escapeHtml(value){return value.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;")}
const PY_KEYWORDS=new Set("False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield".split(" "));
const PY_BUILTINS=new Set("abs all any ascii bin bool breakpoint bytearray bytes callable chr classmethod compile complex delattr dict dir divmod enumerate eval filter float format frozenset getattr globals hasattr hash help hex id input int isinstance issubclass iter len list locals map max memoryview min next object oct open ord pow print property range repr reversed round set setattr slice sorted staticmethod str sum super tuple type vars zip".split(" "));
function highlightPython(source){
 const pattern=/(#[^\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b|\b[A-Za-z_]\w*\b)/g;
 let html="",last=0,match;
 while((match=pattern.exec(source))!==null){
  html+=escapeHtml(source.slice(last,match.index));
  const token=match[0];let cls="";
  if(token.startsWith("#"))cls="tok-comment";
  else if(token.startsWith('"')||token.startsWith("'"))cls="tok-string";
  else if(/^\d/.test(token))cls="tok-number";
  else if(PY_KEYWORDS.has(token))cls="tok-keyword";
  else if(PY_BUILTINS.has(token))cls="tok-builtin";
  else if(/^\s*$/.test(token))cls="";
  else if(/^\w+$/.test(token))cls="tok-function";
  html+=cls?'<span class="'+cls+'">'+escapeHtml(token)+'</span>':escapeHtml(token);
  last=pattern.lastIndex;
 }
 html+=escapeHtml(source.slice(last));
 return html+"\n";
}
const COMPLETIONS=[
 {label:"print",insert:"print()",detail:"built-in"},
 {label:"len",insert:"len()",detail:"built-in"},
 {label:"range",insert:"range()",detail:"built-in"},
 {label:"input",insert:"input()",detail:"built-in"},
 {label:"str",insert:"str()",detail:"built-in"},
 {label:"int",insert:"int()",detail:"built-in"},
 {label:"list",insert:"list()",detail:"built-in"},
 {label:"sum",insert:"sum()",detail:"built-in"},
 {label:"def",insert:"def function_name():\n    ",detail:"function"},
 {label:"class",insert:"class ClassName:\n    ",detail:"class"},
 {label:"for",insert:"for item in items:\n    ",detail:"loop"},
 {label:"if",insert:"if condition:\n    ",detail:"condition"},
 {label:"while",insert:"while condition:\n    ",detail:"loop"},
 {label:"try",insert:"try:\n    \nexcept Exception as error:\n    ",detail:"snippet"},
 {label:"import",insert:"import ",detail:"keyword"},
 {label:"from",insert:"from ",detail:"keyword"},
 {label:"return",insert:"return ",detail:"keyword"}
];
function render(){
 cellsEl.innerHTML="";fileNameEl.textContent=notebookState.path||"Untitled.ipynb";
 if(!notebookState.cells.length){
  const empty=document.createElement("div");empty.className="empty";
  empty.innerHTML='<div class="empty-mark">⌘</div><h2>Start with your first cell</h2><p>Write Python code and run it. Variables will remain available in the next cells, just like IPython.</p><button class="btn primary" id="emptyAdd">＋ Add first code cell</button>';
  cellsEl.appendChild(empty);document.getElementById("emptyAdd").onclick=addCode;return;
 }
 notebookState.cells.forEach((cell,index)=>{
  const card=document.createElement("article");card.className="cell";
  const head=document.createElement("div");head.className="cell-head";
  const count=document.createElement("span");count.className="count";count.textContent=cell.cell_type==="code"?(cell.execution_count==null?"In [ ]":"In ["+cell.execution_count+"]"):"TEXT";
  const kind=document.createElement("span");kind.className="cell-kind";kind.textContent=cell.cell_type==="code"?"Python":"Markdown";
  const spacer=document.createElement("span");spacer.className="spacer";head.append(count,kind,spacer);
  const body=document.createElement("div");body.className="editor-wrap";
  if(cell.cell_type==="code"){
   const shell=document.createElement("div");shell.className="editor-shell";
   const highlight=document.createElement("pre");highlight.className="highlight";highlight.setAttribute("aria-hidden","true");
   const editor=document.createElement("textarea");editor.className="editor";editor.spellcheck=false;editor.autocapitalize="off";editor.autocomplete="off";editor.value=cell.source||"";editor.placeholder="# Write Python code here";
   const popup=document.createElement("div");popup.className="autocomplete";popup.hidden=true;
   const help=document.createElement("div");help.className="editor-help";help.textContent="Tab: indent / accept suggestion · Shift+Enter: run · Ctrl+S: save";
   let matches=[],activeSuggestion=0;
   function syncEditor(){
    cell.source=editor.value;highlight.innerHTML=highlightPython(editor.value);
    shell.style.height=Math.max(82,editor.scrollHeight)+"px";
    highlight.scrollTop=editor.scrollTop;highlight.scrollLeft=editor.scrollLeft;
    highlight.style.transform="translate("+(-editor.scrollLeft)+"px,"+(-editor.scrollTop)+"px)";
    const cursor=editor.selectionStart,lineStart=editor.value.lastIndexOf("\n",cursor-1)+1;
    const prefix=editor.value.slice(lineStart,cursor).match(/[A-Za-z_]\w*$/)?.[0]||"";
    if(!prefix||prefix.length<2){popup.hidden=true;matches=[];return}
    matches=COMPLETIONS.filter(item=>item.label.startsWith(prefix)&&(item.label!==prefix||item.insert!==item.label)).slice(0,7);
    activeSuggestion=0;popup.innerHTML="";
    matches.forEach((item,i)=>{const option=document.createElement("button");option.type="button";option.className="suggestion"+(i===0?" active":"");const label=document.createElement("span");label.textContent=item.label;const detail=document.createElement("small");detail.textContent=item.detail;option.append(label,detail);option.onmousedown=event=>{event.preventDefault();acceptSuggestion(i)};popup.appendChild(option)});
    popup.hidden=matches.length===0;
    if(!popup.hidden){const line=(editor.value.slice(0,cursor).match(/\n/g)||[]).length;popup.style.left="12px";popup.style.top=Math.min(190,line*22+28)+"px"}
   }
   function acceptSuggestion(which=activeSuggestion){
    const item=matches[which];if(!item)return;
    const cursor=editor.selectionStart,lineStart=editor.value.lastIndexOf("\n",cursor-1)+1;
    const prefix=editor.value.slice(lineStart,cursor).match(/[A-Za-z_]\w*$/)?.[0]||"";
    const start=cursor-prefix.length;editor.setRangeText(item.insert,start,cursor,"end");
    popup.hidden=true;editor.focus();syncEditor();
    if(item.insert.endsWith("()")){const pos=start+item.insert.length-1;editor.setSelectionRange(pos,pos)}
   }
   editor.addEventListener("input",syncEditor);
   editor.addEventListener("scroll",()=>{highlight.scrollTop=editor.scrollTop;highlight.scrollLeft=editor.scrollLeft;highlight.style.transform="translate("+(-editor.scrollLeft)+"px,"+(-editor.scrollTop)+"px)"});
   editor.addEventListener("keydown",event=>{
    if(event.key==="Enter"&&event.shiftKey){event.preventDefault();cell.source=editor.value;runCell(index,editor);return}
    if(event.key==="ArrowDown"&&!popup.hidden&&matches.length){event.preventDefault();activeSuggestion=(activeSuggestion+1)%matches.length;[...popup.children].forEach((node,i)=>node.classList.toggle("active",i===activeSuggestion));return}
    if(event.key==="ArrowUp"&&!popup.hidden&&matches.length){event.preventDefault();activeSuggestion=(activeSuggestion-1+matches.length)%matches.length;[...popup.children].forEach((node,i)=>node.classList.toggle("active",i===activeSuggestion));return}
    if((event.key==="Tab"||event.key==="Enter")&&!popup.hidden&&matches.length){event.preventDefault();acceptSuggestion();return}
    if(event.key==="Escape"){popup.hidden=true;return}
    if(event.key==="Tab"){event.preventDefault();editor.setRangeText("    ",editor.selectionStart,editor.selectionEnd,"end");syncEditor();return}
    const pairs={"(":")","[":"]","{":"}","'":"'","\"":"\""};
    if(pairs[event.key]&&!event.ctrlKey&&!event.altKey&&!event.metaKey&&editor.selectionStart===editor.selectionEnd){
      event.preventDefault();const pair=pairs[event.key],at=editor.selectionStart;
      editor.setRangeText(event.key+pair,at,at,"end");editor.setSelectionRange(at+1,at+1);syncEditor();return;
    }
    if(event.key==="Enter"&&editor.selectionStart===editor.selectionEnd){
      const before=editor.value.slice(0,editor.selectionStart),line=before.slice(before.lastIndexOf("\n")+1),indent=(line.match(/^\s*/)||[""])[0],extra=/:\s*$/.test(line)?"    ":"";
      if(indent||extra){event.preventDefault();const insertion="\n"+indent+extra;editor.setRangeText(insertion,editor.selectionStart,editor.selectionEnd,"end");syncEditor()}
    }
   });
   shell.append(highlight,editor,popup);body.append(shell,help);
   const runRow=document.createElement("div");runRow.className="run-row";
   const run=document.createElement("button");run.className="run-cell";run.textContent="▶ Run cell";run.onclick=()=>{cell.source=editor.value;runCell(index,editor)};
   runRow.appendChild(run);body.appendChild(runRow);card.append(head,body);
   syncEditor();
   (cell.outputs||[]).forEach(output=>{const parsed=makeOutput(output);if(!parsed.text&&!parsed.html)return;if(parsed.html&&!parsed.error){const out=document.createElement("div");out.className="output rich-output";out.appendChild(safeNotebookHTML(parsed.html));card.appendChild(out)}else{const out=document.createElement("pre");out.className="output"+(parsed.error?" error":"");out.textContent=parsed.text;card.appendChild(out)}});
  }else{
   const preview=document.createElement("div");preview.className="markdown-preview";
   const actions=document.createElement("div");actions.className="markdown-actions";
   if(cell._editing){
    const editor=document.createElement("textarea");editor.className="markdown-source";editor.value=cell.source||"";editor.placeholder="# Write Markdown...";
    const renderButton=document.createElement("button");renderButton.className="markdown-action primary";renderButton.textContent="✓ Render";
    renderButton.onclick=()=>{cell.source=editor.value;cell._editing=false;render()};
    const cancelButton=document.createElement("button");cancelButton.className="markdown-action";cancelButton.textContent="Cancel";
    cancelButton.onclick=()=>{cell._editing=false;render()};
    actions.append(cancelButton,renderButton);body.append(editor,actions);card.append(head,body);
    editor.focus();
   }else{
    preview.innerHTML=renderMarkdown(cell.source||"");
    preview.title="Click to edit Markdown";
    preview.addEventListener("dblclick",()=>{cell._editing=true;render()});
    const editButton=document.createElement("button");editButton.className="markdown-action";editButton.textContent="✎ Edit";
    editButton.onclick=()=>{cell._editing=true;render()};
    actions.append(editButton);body.append(preview,actions);card.append(head,body);
   }
  }
  cellsEl.appendChild(card);
 });
}
async function refresh(){notebookState=await api("/api/state");render()}
async function addCode(){try{const result=await api("/api/add-code",{});notebookState=result;render();const editors=cellsEl.querySelectorAll(".editor");editors[editors.length-1]?.focus()}catch(e){toast(e.message)}}
async function addMarkdown(){const source=prompt("Markdown cell content:","# Notes");if(source===null)return;try{notebookState=await api("/api/add-markdown",{source});render()}catch(e){toast(e.message)}}
async function runCell(index,editor){if(busy)return;busy=true;setStatus("Running cell…");const cell=notebookState.cells[index],source=editor?editor.value:cell.source;try{const data=await api("/api/execute",{source,index});cell.execution_count=data.cell.execution_count;cell.outputs=data.cell.outputs;cell.source=source;notebookState.execution_count=data.execution_count;render();setStatus(data.success?"Kernel ready":"Cell error")}catch(e){toast(e.message);setStatus("Kernel ready")}finally{busy=false}}
document.getElementById("addCodeBtn").onclick=addCode;document.getElementById("addMarkdownBtn").onclick=addMarkdown;
async function saveNotebook(path){try{const data=await api("/api/save",{path,cells:notebookState.cells});notebookState.path=data.path;fileNameEl.textContent=data.path;toast("Saved: "+data.path);return true}catch(e){toast("Save failed: "+e.message);return false}}
document.getElementById("saveBtn").onclick=()=>saveNotebook(notebookState.path||"notebook.ipynb");
document.getElementById("saveAsBtn").onclick=async()=>{const path=prompt("Save notebook as: ",notebookState.path||"notebook.ipynb");if(path)await saveNotebook(path)};
document.addEventListener("keydown",event=>{if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==="s"){event.preventDefault();saveNotebook(notebookState.path||"notebook.ipynb")}});

document.getElementById("openBtn").onclick=async()=>{const path=prompt("Open notebook (.ipynb) path:");if(!path)return;try{notebookState=await api("/api/load",{path});render();toast("Notebook opened")}catch(e){toast(e.message)}};
document.getElementById("runAllBtn").onclick=async()=>{if(busy)return;busy=true;setStatus("Running all cells…");try{const data=await api("/api/run-all",{cells:notebookState.cells});notebookState=data.state;render();setStatus("Kernel ready")}catch(e){toast(e.message);setStatus("Kernel ready")}finally{busy=false}};
document.getElementById("resetBtn").onclick=async()=>{if(!confirm("Reset variables and execution history? Your cells will be kept."))return;try{notebookState=await api("/api/reset",{});render();toast("Kernel reset")}catch(e){toast(e.message)}};
(async()=>{try{await refresh()}catch(e){toast(e.message);setStatus("Connection error")}})();
</script></body></html>"""


def create_server(notebook: Notebook, host: str = "127.0.0.1", port: int = 8765) -> HTTPServer:
    """Create a localhost-only notebook HTTP server protected by a session token."""
    token = secrets.token_urlsafe(32)
    state: dict[str, Notebook] = {"notebook": notebook}

    class Handler(BaseHTTPRequestHandler):
        server_version = "PyInchantNotebook/1.0"

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send(self, status: int, payload: Any, content_type: str = "application/json") -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if isinstance(payload, (dict, list)) else str(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            if content_type == "text/html":
                self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src 'self' data:")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, status: int, payload: dict[str, Any]) -> None:
            self._send(status, payload)

        def _check_host(self) -> bool:
            actual_port = self.server.server_address[1]
            return self.headers.get("Host", "") in {f"127.0.0.1:{actual_port}", f"localhost:{actual_port}", f"[::1]:{actual_port}"}

        def _check_token(self) -> bool:
            if self.headers.get("X-Pyinchant-Token") != token:
                self._json(403, {"error": "Invalid local notebook session token."})
                return False
            origin = self.headers.get("Origin")
            if origin:
                port_number = self.server.server_address[1]
                allowed = {f"http://127.0.0.1:{port_number}", f"http://localhost:{port_number}", f"http://[::1]:{port_number}"}
                if origin not in allowed:
                    self._json(403, {"error": "Cross-origin notebook requests are blocked."})
                    return False
            return True

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 2_000_000:
                raise ValueError("Request body must be between 1 byte and 2 MB.")
            value = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(value, dict):
                raise ValueError("Expected a JSON object.")
            return value

        def _state(self) -> dict[str, Any]:
            current = state["notebook"]
            return {"path": str(current.path) if current.path else None, "execution_count": current.execution_count, "cells": [cell.to_dict() for cell in current.cells]}

        def do_GET(self) -> None:
            if not self._check_host():
                self._json(403, {"error": "Invalid Host header."})
                return
            route = urlparse(self.path).path
            if route == "/":
                self._send(200, _PAGE.replace("__TOKEN__", json.dumps(token)), "text/html")
            elif route == "/logo.svg":
                logo_path = Path(__file__).parent / "assets" / "notebook-logo.svg"
                try:
                    self._send(200, logo_path.read_text(encoding="utf-8"), "image/svg+xml")
                except OSError:
                    self._json(404, {"error": "Notebook logo not found."})
            elif route == "/api/state":
                self._json(200, self._state())
            else:
                self._json(404, {"error": "Not found."})

        def do_POST(self) -> None:
            if not self._check_host():
                self._json(403, {"error": "Invalid Host header."})
                return
            if not self._check_token():
                return
            route = urlparse(self.path).path
            try:
                payload = self._read_json()
                current = state["notebook"]
                if route == "/api/add-code":
                    current.add_code("")
                    self._json(200, self._state())
                elif route == "/api/execute":
                    source = payload.get("source")
                    if not isinstance(source, str):
                        raise ValueError("Cell source must be text.")
                    index = payload.get("index")
                    if index is not None and (not isinstance(index, int) or isinstance(index, bool)):
                        raise ValueError("Cell index must be an integer.")
                    result = current.execute_cell(source, cell_index=index)
                    cell = current.cells[index] if index is not None else current.cells[-1]
                    self._json(200, {"success": result.success, "execution_count": result.execution_count, "cell": cell.to_dict()})
                elif route == "/api/add-markdown":
                    source = payload.get("source")
                    if not isinstance(source, str):
                        raise ValueError("Markdown source must be text.")
                    current.add_markdown(source)
                    self._json(200, self._state())
                elif route == "/api/save":
                    cells = payload.get("cells")
                    if cells is not None:
                        if not isinstance(cells, list):
                            raise ValueError("Notebook cells must be an array.")
                        synced = []
                        for item in cells:
                            if not isinstance(item, dict) or item.get("cell_type") not in {"code", "markdown"}:
                                raise ValueError("Invalid notebook cell.")
                            source = item.get("source", "")
                            if not isinstance(source, str):
                                raise ValueError("Cell source must be text.")
                            outputs = item.get("outputs", [])
                            if not isinstance(outputs, list):
                                outputs = []
                            synced.append(NotebookCell(item["cell_type"], source, item.get("execution_count"), outputs))
                        current.cells = synced
                    path = payload.get("path")
                    destination = Path(path) if isinstance(path, str) and path.strip() else None
                    saved = current.save(destination)
                    self._json(200, {"path": str(saved)})
                elif route == "/api/load":
                    path = payload.get("path")
                    if not isinstance(path, str) or not path.strip():
                        raise ValueError("A notebook path is required.")
                    state["notebook"] = Notebook.load(path)
                    self._json(200, self._state())
                elif route == "/api/reset":
                    current.reset()
                    self._json(200, self._state())
                elif route == "/api/run-all":
                    cells = payload.get("cells")
                    if cells is not None:
                        if not isinstance(cells, list):
                            raise ValueError("Notebook cells must be an array.")
                        synced = []
                        for item in cells:
                            if not isinstance(item, dict) or item.get("cell_type") not in {"code", "markdown"}:
                                raise ValueError("Invalid notebook cell.")
                            source = item.get("source", "")
                            if not isinstance(source, str):
                                raise ValueError("Cell source must be text.")
                            synced.append(NotebookCell(item["cell_type"], source))
                        current.cells = synced
                    results = current.run_all()
                    self._json(200, {"success": all(item.success for item in results), "results": [{"success": item.success, "execution_count": item.execution_count} for item in results], "state": self._state()})
                else:
                    self._json(404, {"error": "Not found."})
            except (OSError, ValueError, TypeError, IndexError, json.JSONDecodeError) as error:
                self._json(400, {"error": str(error)})

    server = HTTPServer((host, port), Handler)
    server.notebook_token = token
    return server


def serve_notebook(notebook: Notebook, host: str = "127.0.0.1", port: int = 8765, open_browser: bool = True) -> None:
    """Serve the browser notebook until the user presses Ctrl+C."""
    import webbrowser

    server = create_server(notebook, host, port)
    address, actual_port = server.server_address[:2]
    url = "http://" + str(address) + ":" + str(actual_port) + "/"
    print("PyInchant Notebook is running at " + url)
    print("Keep this terminal open. Press Ctrl+C to stop the notebook.")
    if open_browser:
        webbrowser.open_new_tab(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping PyInchant Notebook...")
    finally:
        server.server_close()
