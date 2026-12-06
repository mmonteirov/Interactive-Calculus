/* ==========================================================
   Interactive Calculus — utilitários Three.js compartilhados
   Depende de THREE (r128) e THREE.OrbitControls.

   Convenção de eixos: na matemática usamos (x, y, z) com z "para cima".
   No Three.js o eixo vertical é Y. Fazemos o mapeamento
        matemática (x, y, z)  ->  Three.js (x, z, -y)
   que preserva a orientação (sistema destro).
   ========================================================== */
(function (global) {
  'use strict';

  function toWorld(x, y, z) {
    return new THREE.Vector3(x, z, -y);
  }

  /** Cria cena, câmera, renderizador, controles e loop de renderização. */
  function createStage(container, opts = {}) {
    const scene = new THREE.Scene();

    const camera = new THREE.PerspectiveCamera(45, 1, 0.01, 2000);
    camera.position.set(12, 10, 12);

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setClearColor(0x000000, 0);
    container.appendChild(renderer.domElement);

    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;

    scene.add(new THREE.AmbientLight(0xffffff, 0.65));
    const sun = new THREE.DirectionalLight(0xffffff, 0.55);
    sun.position.set(10, 25, 15);
    scene.add(sun);
    const fill = new THREE.DirectionalLight(0xffffff, 0.25);
    fill.position.set(-15, 8, -10);
    scene.add(fill);

    // Rótulos dos eixos em HTML (sempre legíveis)
    const labels = [];
    function addLabel(text, color, worldPos) {
      const el = document.createElement('div');
      el.className = 'axis-label';
      el.textContent = text;
      el.style.color = color;
      container.appendChild(el);
      const item = { el, pos: worldPos.clone() };
      labels.push(item);
      return item;
    }

    function resize() {
      const w = container.clientWidth, h = container.clientHeight;
      if (!w || !h) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    }
    new ResizeObserver(resize).observe(container);
    resize();

    const onFrame = [];
    const tmp = new THREE.Vector3();
    function loop(time) {
      requestAnimationFrame(loop);
      onFrame.forEach(fn => fn(time));
      controls.update();
      renderer.render(scene, camera);
      const w = container.clientWidth, h = container.clientHeight;
      for (const l of labels) {
        tmp.copy(l.pos).project(camera);
        const visible = tmp.z < 1 && l.el.dataset.hidden !== '1';
        l.el.style.display = visible ? 'block' : 'none';
        l.el.style.left = ((tmp.x + 1) / 2) * w + 'px';
        l.el.style.top = ((1 - tmp.y) / 2) * h + 'px';
      }
    }
    requestAnimationFrame(loop);

    /** Enquadra a câmera numa caixa (THREE.Box3). */
    function frame(box, dir = new THREE.Vector3(1, 0.8, 1.1)) {
      const center = box.getCenter(new THREE.Vector3());
      const size = box.getSize(new THREE.Vector3()).length() || 10;
      const dist = size * (opts.zoom || 1.05);
      camera.position.copy(center).add(dir.clone().normalize().multiplyScalar(dist));
      camera.near = size / 500;
      camera.far = size * 50;
      camera.updateProjectionMatrix();
      controls.target.copy(center);
      controls.update();
    }

    return { scene, camera, renderer, controls, addLabel, labels, frame, onFrame, resize };
  }

  /** Eixos x, y, z (matemáticos) com setas e rótulos. */
  function createAxes(stage, length, origin = new THREE.Vector3()) {
    const group = new THREE.Group();
    const defs = [
      ['x', 0xe11d48, '#e11d48', toWorld(1, 0, 0)],
      ['y', 0x16a34a, '#16a34a', toWorld(0, 1, 0)],
      ['z', 0x2563eb, '#2563eb', toWorld(0, 0, 1)]
    ];
    const items = [];
    for (const [name, hex, css, dir] of defs) {
      const arrow = new THREE.ArrowHelper(dir, origin, length, hex, length * 0.06, length * 0.03);
      group.add(arrow);
      const label = stage.addLabel(name, css, origin.clone().add(dir.clone().multiplyScalar(length * 1.08)));
      items.push(label);
    }
    stage.scene.add(group);
    return {
      group,
      dispose() {
        stage.scene.remove(group);
        group.traverse(o => { o.geometry && o.geometry.dispose(); o.material && o.material.dispose(); });
        items.forEach(l => {
          l.el.remove();
          const i = stage.labels.indexOf(l);
          if (i >= 0) stage.labels.splice(i, 1);
        });
      }
    };
  }

  /** Seta robusta: ignora vetores nulos ou não finitos. */
  function arrow(origin, vec, color, opts = {}) {
    const len = vec.length();
    if (!Number.isFinite(len) || len < 1e-9) return null;
    const head = opts.head ?? Math.min(len * 0.3, opts.maxHead ?? 0.6);
    const a = new THREE.ArrowHelper(vec.clone().normalize(), origin, len, color, head, head * 0.55);
    if (opts.thick) {
      // Haste mais grossa (linhas WebGL têm 1px): adiciona um cilindro
      const r = opts.thick;
      const cyl = new THREE.Mesh(
        new THREE.CylinderGeometry(r, r, Math.max(len - head, 1e-6), 12),
        new THREE.MeshPhongMaterial({ color })
      );
      cyl.position.y = (len - head) / 2;
      a.add(cyl);
      a.line.visible = false;
      a.cone.material = new THREE.MeshPhongMaterial({ color });
    }
    return a;
  }

  /** Tubo suave por uma lista de pontos (linhas WebGL não aceitam espessura). */
  function tube(points, radius, color, opts = {}) {
    if (points.length < 2) return null;
    const curve = new THREE.CatmullRomCurve3(points, false, 'centripetal');
    const geo = new THREE.TubeGeometry(curve, Math.min(1200, points.length * 2), radius, 10, false);
    const mat = new THREE.MeshPhongMaterial({ color, shininess: 60, ...opts });
    return new THREE.Mesh(geo, mat);
  }

  /** Remove um objeto da cena liberando a memória da GPU. */
  function disposeObject(scene, obj) {
    if (!obj) return null;
    scene.remove(obj);
    obj.traverse(o => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) {
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach(m => { if (m.map) m.map.dispose(); m.dispose(); });
      }
    });
    return null;
  }

  global.Stage = { toWorld, createStage, createAxes, arrow, tube, disposeObject };
})(window);
