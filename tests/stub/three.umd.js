(function(){
const mk = () => { const h = { get(t, k) { if (k in t) return t[k]; if (k === Symbol.toPrimitive) return () => 0; if (k === "then") return undefined; const f = function () { return P(); }; return new Proxy(f, h); }, apply() { return P(); }, construct() { return P(); }, set(t, k, v) { t[k] = v; return true; } }; return h; };
const P = () => new Proxy(function () {}, mk());
class Base { constructor(...a) { const U = {}; this.uniforms = new Proxy(U, { get(t, k) { if (!(k in t)) t[k] = { value: null }; return t[k]; } }); this.position = P(); this.rotation = P(); this.scale = P(); this.quaternion = P(); this.image = { width: 1, height: 1 }; this.domElement = document.createElement("canvas"); return new Proxy(this, { get(t, k) { if (k in t) return t[k]; if (k === "then") return undefined; return P(); } }); } }
class WebGLRenderer extends Base {} class Scene extends Base {} class Group extends Base {} class Mesh extends Base {} class OrthographicCamera extends Base {}
class BoxGeometry extends Base {} class PlaneGeometry extends Base {} class MeshBasicMaterial extends Base {} class ShaderMaterial extends Base { constructor(o) { super(); const u = (o && o.uniforms) || {}; Object.keys(u).forEach((k) => { if (u[k].value == null) u[k].value = null; }); this.__u = u; return new Proxy(this, { get(t, k) { if (k === "uniforms") return new Proxy(u, { get(a, n) { if (!(n in a)) a[n] = { value: null }; return a[n]; } }); if (k in t) return t[k]; if (k === "then") return undefined; return P(); } }); } }
class CanvasTexture extends Base {} class DataTexture extends Base {} class Euler extends Base {} class Matrix4 extends Base {} class Quaternion extends Base {}
class Vector2 extends Base {} class Vector3 extends Base {} class Vector4 { constructor(...a) { this.v = a; } set(...a) { this.v = a; return this; } }
class TextureLoader extends Base { load(u, ok) { const t = new Base(); setTimeout(() => ok && ok(t), 10); return t; } }
const AdditiveBlending = 2, DoubleSide = 2, LinearFilter = 1006, LinearSRGBColorSpace = "srgb-linear";

const MathUtils={degToRad:(d)=>d*Math.PI/180,radToDeg:(r)=>r*180/Math.PI,clamp:(v,a,b)=>Math.max(a,Math.min(b,v)),lerp:(a,b,t)=>a+(b-a)*t,smoothstep:(x,a,b)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)},generateUUID:()=>String(Math.random())};
const NS={MathUtils,WebGLRenderer,Scene,Group,Mesh,OrthographicCamera,BoxGeometry,PlaneGeometry,MeshBasicMaterial,ShaderMaterial,CanvasTexture,DataTexture,Euler,Matrix4,Quaternion,Vector2,Vector3,Vector4,TextureLoader,AdditiveBlending,DoubleSide,LinearFilter,LinearSRGBColorSpace};
const cache={};
window.THREE=new Proxy(NS,{get(t,k){if(k in t)return t[k];if(typeof k!=='string')return undefined;if(/^[A-Z][A-Z0-9_]*$/.test(k)||/(Blending|Side|Filter|Space|Mapping|Wrapping|Format|Encoding|Operation|ToneMapping)$/.test(k))return 1;return cache[k]||(cache[k]=class extends Base{});}});
})();
