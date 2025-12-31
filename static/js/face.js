
// Simple webcam capture and send as PNG base64
async function setupCamera(videoEl) {
  const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
  videoEl.srcObject = stream;
  await new Promise(r => videoEl.onloadedmetadata = r);
  videoEl.play();
  return () => stream.getTracks().forEach(t => t.stop());
}

function snapshotPNG(videoEl) {
  const canvas = document.createElement('canvas');
  canvas.width = videoEl.videoWidth;
  canvas.height = videoEl.videoHeight;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(videoEl, 0, 0);
  return canvas.toDataURL('image/png'); // "data:image/png;base64,..."
}

async function postJSON(url, body) {
  const r = await fetch(url, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(body)
  });
  return await r.json();
}

window.FaceCapture = { setupCamera, snapshotPNG, postJSON };
