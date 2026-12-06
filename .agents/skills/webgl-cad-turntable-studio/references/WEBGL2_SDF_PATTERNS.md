# Zero-CDN WebGL2 SDF CAD & Analytical Sphere-Tracing Patterns

## 1. Damped Analytical Newton-Raphson Vertex Snap in JavaScript
After extracting 256-case Marching Cubes vertices `posArr` on a tight per-part bounding box (`pitch = 1.4–2.4 mm`), run `2` Newton projection iterations before uploading `Float32Array` VBOs to WebGL2 (`OES_element_index_uint`):

```js
const eh = 0.14, inv2h = 0.5 / eh;
for (let m = 0; m < nv; m++) {
  let px = posArr[m*3], py = posArr[m*3+1], pz = posArr[m*3+2];
  for (let it = 0; it < 2; it++) {
    const f0 = fn(px, py, pz);
    if (Math.abs(f0) < 0.006) break;
    const gx = (fn(px+eh,py,pz)-fn(px-eh,py,pz)) * inv2h;
    const gy = (fn(px,py+eh,pz)-fn(px,py-eh,pz)) * inv2h;
    const gz = (fn(px,py,pz+eh)-fn(px,py,pz-eh)) * inv2h;
    const g2 = gx*gx + gy*gy + gz*gz;
    if (g2 > 0.08) {
      const st = Math.max(-0.5 * pitch, Math.min(0.5 * pitch, -0.82 * f0 / g2));
      px += st * gx; py += st * gy; pz += st * gz;
    }
  }
  posArr[m*3] = px; posArr[m*3+1] = py; posArr[m*3+2] = pz;
  const gx = fn(px+eh,py,pz)-fn(px-eh,py,pz);
  const gy = fn(px,py+eh,pz)-fn(px,py-eh,pz);
  const gz = fn(px,py,pz+eh)-fn(px,py,pz-eh);
  const gln = Math.hypot(gx, gy, gz) || 1;
  nrmArr[m*3] = gx/gln; nrmArr[m*3+1] = gy/gln; nrmArr[m*3+2] = gz/gln;
}
```

## 2. Two-Pass Opaque + Translucent Silicone/Glass Depth Draw Order
```js
gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
// Pass 1: Opaque PLA, Concrete, M6 Bolts (Cyan) & 45° Conical Pins (Gold)
gl.depthMask(true); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE);
for (const item of drawList) if (item.color[3] >= 0.99) drawItem(item);

// Pass 2: Translucent Shore 25A Silicone & Stained Glass
gl.depthMask(false); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK);
for (const item of drawList) if (item.color[3] < 0.99) drawItem(item);
gl.depthMask(true); gl.disable(gl.CULL_FACE);
```

## 3. Exact Analytical-SDF Python Sphere-Tracing Rule
When generating high-resolution PNG plates, **never** pre-bake a coarse `1.2–1.5 mm` 3D NumPy array and trilinearly interpolate it. Instead:
1. Intersect rays against each part's tight world AABB (`ray_aabb_intersect`) to cull `> 55%` of rays immediately.
2. Evaluate `sdf_world(px, py, pz)` directly on active 1D NumPy vectors using conservative step `max(0.32, 0.78 * d)` (prevents overshooting `45°` chamfered boolean lips where $|\nabla\phi| \approx 1.15$).
3. Refine hits with `5` bisection iterations (`< 0.02 mm` precision) and central-difference normals at `eps = 0.08 mm`.
