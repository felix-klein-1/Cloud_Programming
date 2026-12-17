const config = window.CONFIG;
let token = null;

const $ = (id) => document.getElementById(id);
const show = (id) => $(id).classList.remove("hidden");

async function login() {
  const response = await fetch(`https://cognito-idp.${config.region}.amazonaws.com/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-amz-json-1.1",
      "X-Amz-Target": "AWSCognitoIdentityProviderService.InitiateAuth",
    },
    body: JSON.stringify({
      AuthFlow: "USER_PASSWORD_AUTH",
      ClientId: config.clientId,
      AuthParameters: { USERNAME: $("username").value, PASSWORD: $("password").value },
    }),
  });
  const data = await response.json();
  if (!response.ok) {
    $("message").textContent = data.message || "Anmeldung fehlgeschlagen";
    return;
  }
  token = data.AuthenticationResult.IdToken;
  $("login").classList.add("hidden");
  $("message").textContent = "";
  show("upload");
}

async function api(method, path, body) {
  const response = await fetch(config.apiUrl + path, {
    method,
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  return response.json();
}

async function upload() {
  const file = $("file").files[0];
  const job = await api("POST", "/jobs", { contentType: file.type });

  const form = new FormData();
  Object.entries(job.upload.fields).forEach(([key, value]) => form.append(key, value));
  form.append("file", file);
  await fetch(job.upload.url, { method: "POST", body: form });

  show("result");
  $("downloads").innerHTML = "";
  poll(job.jobId);
}

async function poll(jobId) {
  const job = await api("GET", `/jobs/${jobId}`);
  $("status").textContent = job.status;
  if (job.status !== "DONE") {
    setTimeout(() => poll(jobId), 2000);
    return;
  }
  $("downloads").innerHTML = `
    <img src="${job.downloads.preview}" alt="Vorschau">
    <p><a href="${job.downloads.preview}">Vorschau herunterladen</a> ·
       <a href="${job.downloads.web}">Webversion herunterladen</a></p>`;
}

$("loginButton").addEventListener("click", login);
$("uploadButton").addEventListener("click", upload);
