// Bake orthographic views once. The map compositor keeps its existing camera,
// draw order and hit targets, including on devices without a WebGL context.
function createEquipmentViews() {
  const views = new Map();
  let renderer;
  const geometries = [];
  const materials = new Map();
  try {
    renderer = new THREE.WebGLRenderer({alpha: true, antialias: true});
    renderer.setSize(128, 128, false);
    renderer.setClearColor(0, 0);
    const scene = new THREE.Scene();
    const camera = new THREE.OrthographicCamera(-1.6, 1.6, 1.6, -1.6, 0.1, 30);
    camera.position.set(4, 4, 6);
    camera.lookAt(0, 1.1, 0);
    scene.add(new THREE.HemisphereLight(0xfff4d9, 0x656d60, 2));
    const sun = new THREE.DirectionalLight(0xffead0, 2.3);
    sun.position.set(-4, 8, 4);
    scene.add(sun);
    function part(parent, shape, color, x, y, z) {
      geometries.push(shape);
      if (!materials.has(color)) materials.set(color, new THREE.MeshStandardMaterial({color}));
      const mesh = new THREE.Mesh(shape, materials.get(color));
      mesh.position.set(x, y, z);
      parent.add(mesh);
      return mesh;
    }
    function box(parent, color, position, size) {
      return part(parent, new THREE.BoxGeometry(...size), color, ...position);
    }
    function capture(key, model) {
      scene.add(model);
      renderer.render(scene, camera);
      const view = document.createElement('canvas');
      view.width = view.height = 128;
      view.getContext('2d').drawImage(renderer.domElement, 0, 0);
      views.set(key, view);
      scene.remove(model);
    }
    // A tapered lattice mast sits beside the ISP office.
    const mast = new THREE.Group();
    const foot = n => new THREE.Vector3(Math.cos(n) * .43, .08, Math.sin(n) * .43);
    const top = n => new THREE.Vector3(Math.cos(n) * .13, 2.28, Math.sin(n) * .13);
    function strut(start, end, radius, color) {
      const axis = end.clone().sub(start);
      const center = start.clone().lerp(end, .5);
      const rod = part(mast, new THREE.CylinderGeometry(radius, radius, axis.length(), 6),
        color, center.x, center.y, center.z);
      rod.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), axis.normalize());
    }
    for (let leg = 0; leg < 3; leg++) {
      const angle = leg * Math.PI * 2 / 3;
      const next = angle + Math.PI * 2 / 3;
      strut(foot(angle), top(angle), .047, 0x63716c);
      for (let level = 0; level < 3; level++) {
        strut(foot(angle).lerp(top(angle), level / 3),
          foot(next).lerp(top(next), (level + 1) / 3), .029, 0xa8aaa0);
      }
    }
    box(mast, 0xe5dfc9, [.16, 2.13, .07], [.21, .74, .13]);
    box(mast, 0xae523e, [0, 2.54, 0], [.11, .12, .11]);
    capture('mast', mast);
    const stake = new THREE.Group();
    box(stake, 0x756249, [0, .92, 0], [.15, 1.84, .15]);
    box(stake, 0xe1bd68, [0, 1.67, 0], [.92, .52, .12]);
    box(stake, 0x4c5148, [0, 1.67, .08], [.55, .09, .04]);
    capture('site', stake);
    for (const [key, accent] of Object.entries({ready:0x779ca2, online:0x419182, fault:0xc15941})) {
      const cabinet = new THREE.Group();
      box(cabinet, 0x686959, [0, .1, 0], [1.32, .2, 1]);
      box(cabinet, 0x585f55, [0, .45, 0], [.23, .72, .23]);
      box(cabinet, 0x9baba0, [0, 1.39, 0], [1.14, 1.42, .62]);
      box(cabinet, 0xe0decb, [0, 1.4, .33], [1.02, 1.25, .06]);
      box(cabinet, accent, [0, 1.71, .38], [1, .23, .05]);
      for (const y of [1.03, 1.15, 1.27]) box(cabinet, 0x535e56, [-.12, y, .38], [.49, .045, .04]);
      box(cabinet, 0x48564d, [.36, 1.35, .4], [.065, .28, .055]);
      box(cabinet, 0x596e65, [0, 2.15, 0], [1.3, .13, .84]);
      capture(key, cabinet);
    }
  } catch (error) {
    console.warn('Tampilan peralatan 3D tidak tersedia.', error);
  } finally {
    geometries.forEach(shape => shape.dispose());
    materials.forEach(material => material.dispose());
    if (renderer) {
      renderer.dispose();
      renderer.forceContextLoss();
    }
  }
  return views;
}
const equipmentViews = createEquipmentViews();
