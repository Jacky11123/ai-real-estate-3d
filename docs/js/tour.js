export function createTourManager(stops, camCtrl, floorMgr, onStatusChange) {
  let index = 0;
  let running = false;
  let paused = false;
  let timer = null;

  function applyStop(stop) {
    if (floorMgr && stop.hideNodes) {
      floorMgr.applyFloorPreset({ hide: stop.hideNodes });
    } else if (floorMgr) {
      floorMgr.applyFloorPreset({ hide: [] });
    }
    camCtrl.flyTo(stop.position, stop.target, 1400);
    onStatusChange(`導覽中 (${index + 1}/${stops.length})：${stop.name}`, { running: true, paused: false });
  }

  function scheduleNext() {
    clearTimeout(timer);
    if (!running || paused) return;
    const dur = (stops[index]?.duration || 3.2) * 1000;
    timer = setTimeout(() => {
      if (!running || paused) return;
      index++;
      if (index >= stops.length) {
        stop();
        return;
      }
      applyStop(stops[index]);
      scheduleNext();
    }, dur);
  }

  function start() {
    if (!stops.length) return;
    index = 0;
    running = true;
    paused = false;
    camCtrl.setAutoRotate(false);
    applyStop(stops[0]);
    scheduleNext();
  }

  function togglePause() {
    if (!running) return;
    paused = !paused;
    if (paused) {
      clearTimeout(timer);
      onStatusChange(`已暫停：${stops[index].name}`, { running: true, paused: true });
    } else {
      onStatusChange(`導覽中 (${index + 1}/${stops.length})：${stops[index].name}`, { running: true, paused: false });
      scheduleNext();
    }
  }

  function stop() {
    clearTimeout(timer);
    running = false;
    paused = false;
    index = 0;
    if (floorMgr) floorMgr.applyFloorPreset({ hide: [] });
    onStatusChange('待機中', { running: false, paused: false });
  }

  return { start, togglePause, stop };
}
