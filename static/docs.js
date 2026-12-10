"use strict";
const operations = {
  validarNome: {path:"/validations/name", body:{nome:"Maria da Silva"}},
  validarDocumento: {path:"/validations/document", body:{tipo:"cpf",valor:"52998224725"}}
};
const dialog = document.getElementById("tester");
let current, opener;
function addTesters() {
  for (const [id, operation] of Object.entries(operations)) {
    const section = document.querySelector(`[data-section-id="operation/${id}"]`);
    if (!section || section.querySelector(".try-request")) continue;
    const button = document.createElement("button");
    button.className = "try-request";
    button.textContent = "Try it";
    button.addEventListener("click", () => {
      current = operation; opener = button;
      document.getElementById("endpoint").textContent = "POST " + operation.path;
      document.getElementById("payload").value = JSON.stringify(operation.body, null, 2);
      document.getElementById("response").textContent = "Response will appear here.";
      document.getElementById("request-status").textContent = "Use synthetic examples. Submitted values are not stored by the application.";
      dialog.showModal();
    });
    const heading = section.querySelector("h2");
    if (heading) heading.insertAdjacentElement("afterend", button);
  }
}
dialog.addEventListener("close", () => opener?.focus());
document.getElementById("send").addEventListener("click", async function () {
  const status = document.getElementById("request-status");
  try {
    const body = JSON.parse(document.getElementById("payload").value);
    this.disabled = true; status.textContent = "Sending request…";
    const response = await fetch(current.path, {method:"POST", headers:{"Content-Type":"application/json",Authorization:"Bearer " + document.getElementById("token").value.trim()}, body:JSON.stringify(body), signal:AbortSignal.timeout(30000)});
    const result = await response.json();
    status.textContent = `HTTP ${response.status}`;
    document.getElementById("response").textContent = JSON.stringify(result, null, 2);
  } catch (error) { status.textContent = error instanceof SyntaxError ? "Enter valid JSON before sending." : "Request failed or timed out. Please try again."; }
  finally {this.disabled = false;}
});
document.getElementById("copy").addEventListener("click", async () => {
  const quote = value => "'" + value.replaceAll("'", "'" + String.fromCharCode(92) + "''") + "'";
  try {
    const body = JSON.stringify(JSON.parse(document.getElementById("payload").value));
    await navigator.clipboard.writeText(`curl -X POST ${quote(location.origin + current.path)} -H ${quote("Authorization: Bearer " + document.getElementById("token").value.trim())} -H 'Content-Type: application/json' -d ${quote(body)}`);
    document.getElementById("request-status").textContent = "cURL copied.";
  } catch {document.getElementById("request-status").textContent = "Could not copy. Check the JSON and clipboard permissions.";}
});
Redoc.init("/openapi.json", {
 disableGoogleFont:true, hideDownloadButtons:false, hideHostname:true, requiredPropsFirst:true,
 theme:{colors:{primary:{main:"#67cddd"},text:{primary:"#dce5eb",secondary:"#a6b9c6"},border:{dark:"#38505e",light:"#293e4b"},http:{post:"#16799c",get:"#287e65"}},
 typography:{fontSize:"15px",fontFamily:"Segoe UI, Arial, sans-serif",headings:{fontFamily:"Segoe UI, Arial, sans-serif",fontWeight:"400"},code:{fontFamily:"Consolas, monospace",color:"#7fd7df",backgroundColor:"#182c38"}},
 sidebar:{width:"260px",backgroundColor:"#14212a",textColor:"#b9ccd7",activeTextColor:"#7cdeea",groupItems:{textTransform:"uppercase"}},
 rightPanel:{backgroundColor:"#1c2c36",textColor:"#e3edf2"},codeBlock:{backgroundColor:"#0b151c"},schema:{linesColor:"#38505e",nestedBackground:"#172731"}}
}, document.getElementById("redoc"), () => {addTesters(); new MutationObserver(addTesters).observe(document.getElementById("redoc"),{childList:true,subtree:true});});
