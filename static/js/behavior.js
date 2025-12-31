// Lightweight client-side collector for behavioral features
// Captures: keydown/up timings to compute hold & latency; mousemove for speeds

(function(){
  const KS_WINDOW_MS = 5000;  // gather for 5s
  const MS_WINDOW_MS = 5000;

  const ks = {
    holds: [], // durations
    latencies: [], // time between consecutive keydowns
    lastDownTs: null,
    lastKeyUpTs: null,
    chars: 0
  };

  const ms = {
    speeds: [], // px/s instantaneous
    pathLen: 0,
    last: null,
    idleTime: 0,
    startedAt: null
  };

  function onKeyDown(e){
    const now = performance.now();
    // latency from previous keyup to this keydown
    if (ks.lastKeyUpTs !== null){
      ks.latencies.push(now - ks.lastKeyUpTs);
    }
    ks.lastDownTs = now;
  }
  function onKeyUp(e){
    const now = performance.now();
    if (ks.lastDownTs !== null){
      ks.holds.push(now - ks.lastDownTs);
      ks.chars += 1;
    }
    ks.lastKeyUpTs = now;
  }

  function onMouseMove(e){
    const now = performance.now();
    if (!ms.startedAt) ms.startedAt = now;
    if (ms.last){
      const dt = (now - ms.last.t)/1000.0;
      const dx = e.clientX - ms.last.x;
      const dy = e.clientY - ms.last.y;
      const dist = Math.hypot(dx,dy);
      ms.pathLen += dist;
      if (dt > 0){
        const sp = dist / dt;
        ms.speeds.push(sp);
      }
      if (dist < 1){
        ms.idleTime += (now - ms.last.t);
      }
    }
    ms.last = {x:e.clientX, y:e.clientY, t:now};
  }

  function summarize(){
    const now = performance.now();
    const ksHoldMean = avg(ks.holds);
    const ksHoldStd  = std(ks.holds);
    const ksLatMean  = avg(ks.latencies);
    const ksLatStd   = std(ks.latencies);
    const elapsedSec = (now - (ms.startedAt || now)) / 1000.0;
    const typingSpeed = elapsedSec > 0 ? (ks.chars / elapsedSec) : 0;

    const msAvgSpeed = avg(ms.speeds);
    const msStdSpeed = std(ms.speeds);
    const msPathLen  = ms.pathLen;
    const idleRatio  = (ms.startedAt ? (ms.idleTime / (now - ms.startedAt)) : 0);

    return {
      keystroke: {
        mean_hold_ms: ksHoldMean || 0,
        std_hold_ms: ksHoldStd || 0,
        mean_latency_ms: ksLatMean || 0,
        std_latency_ms: ksLatStd || 0,
        typing_speed_cps: typingSpeed || 0
      },
      mouse: {
        avg_speed_px_s: msAvgSpeed || 0,
        std_speed_px_s: msStdSpeed || 0,
        path_len_px: msPathLen || 0,
        idle_ratio: idleRatio || 0
      }
    };
  }

  function avg(arr){ if (!arr.length) return 0; return arr.reduce((a,b)=>a+b,0)/arr.length; }
  function std(arr){ if (arr.length<2) return 0; const m=avg(arr); return Math.sqrt(arr.reduce((s,x)=>s+(x-m)*(x-m),0)/(arr.length-1)); }

  // Export API
  window.BehaviorCollector = {
    start: function(){
      ks.holds = []; ks.latencies = []; ks.lastDownTs = null; ks.lastKeyUpTs = null; ks.chars = 0;
      ms.speeds = []; ms.pathLen = 0; ms.last = null; ms.idleTime = 0; ms.startedAt = null;
      window.addEventListener('keydown', onKeyDown);
      window.addEventListener('keyup', onKeyUp);
      window.addEventListener('mousemove', onMouseMove);
    },
    stop: function(){
      window.removeEventListener('keydown', onKeyDown);
      window.removeEventListener('keyup', onKeyUp);
      window.removeEventListener('mousemove', onMouseMove);
      return summarize();
    }
  };

})();
