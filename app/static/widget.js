/* Clinic chat widget — the clinic pastes this into its website:
   <script src="https://YOUR-BACKEND/static/widget.js"
           data-clinic="CLINIC_ID" data-url="https://YOUR-BACKEND"></script> */
(function () {
  var s = document.currentScript;
  var clinicId = s.getAttribute("data-clinic");
  var backend = s.getAttribute("data-url");
  if (!backend) backend = window.location.origin;
  if (!clinicId) { console.error("widget: missing data-clinic"); return; }

  var box = document.createElement("div");
  box.style.cssText = "position:fixed;bottom:20px;right:20px;z-index:99999;font-family:sans-serif";
  var btn = document.createElement("button");
  btn.textContent = "💬 Chat with us";
  btn.style.cssText = "background:#7c3aed;color:#fff;border:none;border-radius:24px;padding:12px 20px;cursor:pointer;font-size:14px;box-shadow:0 4px 12px rgba(0,0,0,.25)";
  var panel = document.createElement("div");
  panel.style.cssText = "display:none;flex-direction:column;width:320px;height:420px;background:#fff;border-radius:16px;box-shadow:0 8px 30px rgba(0,0,0,.3);overflow:hidden";
  var head = document.createElement("div");
  head.textContent = "Clinic Chat";
  head.style.cssText = "background:#7c3aed;color:#fff;padding:12px 16px;font-weight:bold";
  var log = document.createElement("div");
  log.style.cssText = "flex:1;overflow-y:auto;padding:12px;font-size:13px";
  var input = document.createElement("input");
  input.placeholder = "Type your message...";
  input.style.cssText = "border:none;border-top:1px solid #eee;padding:12px;font-size:13px;outline:none";
  var thread = localStorage.getItem("clinic_widget_thread") || "";
  function addMsg(who, text) {
    var d = document.createElement("div");
    d.style.cssText = "margin-bottom:8px;white-space:pre-wrap" +
      (who === "you" ? ";text-align:right;color:#555" : ";color:#111");
    d.textContent = text;
    log.appendChild(d); log.scrollTop = log.scrollHeight;
  }
  btn.onclick = function () {
    panel.style.display = panel.style.display === "none" ? "flex" : "none";
  };
  input.onkeydown = function (e) {
    if (e.key !== "Enter" || !input.value.trim()) return;
    var text = input.value.trim(); input.value = "";
    addMsg("you", text);
    fetch(backend + "/api/webhooks/widget/" + clinicId, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ thread_id: thread, text: text })
    }).then(function (r) { return r.json(); }).then(function (d) {
      if (d.thread_id) { thread = d.thread_id; localStorage.setItem("clinic_widget_thread", thread); }
      if (d.reply) addMsg("agent", d.reply);
    }).catch(function () { addMsg("agent", "Connection problem — please try again."); });
  };
  panel.appendChild(head); panel.appendChild(log); panel.appendChild(input);
  box.appendChild(panel); box.appendChild(btn);
  document.body.appendChild(box);
})();
