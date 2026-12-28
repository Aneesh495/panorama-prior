"use strict";
class World {
  constructor(canvas, pick) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.pick = pick;
    this.center = {lat:0, lon:0};
    this.zoom = 1;
    this.candidates = [];
    this.areas = {};
    this.marker = null;
    this.truth = null;
    this.model = null;
    this.enabled = true;
    new ResizeObserver(() => this.draw()).observe(canvas);
    canvas.addEventListener("click", e => {
      const point = this.inverse(e.offsetX,e.offsetY);
      if (this.enabled && Math.abs(point.lon)<=180 && Math.abs(point.lat)<=90) this.pick(point);
    });
    canvas.addEventListener("keydown", e => {
      const move = {ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];
      if (!move || !this.enabled) return;
      e.preventDefault();
      const p = this.marker || this.center;
      this.pick({lat:Math.min(90,Math.max(-90,p.lat+move[1]/this.zoom)),
                 lon:Math.min(180,Math.max(-180,p.lon+move[0]/this.zoom))});
    });
    canvas.addEventListener("pointermove",e=>{
      const point=this.inverse(e.offsetX,e.offsetY);
      const nearest=this.candidates.find(p=>Math.hypot(...this.xy(p).map((v,i)=>v-[e.offsetX,e.offsetY][i]))<10);
      if (nearest) this.inspect(nearest);
    });
  }
  xy({lon,lat}) {
    return [this.w/2+(lon-this.center.lon)*this.scale, this.h/2-(lat-this.center.lat)*this.scale];
  }
  inverse(x,y) {
    return {lon:(x-this.w/2)/this.scale+this.center.lon,lat:(this.h/2-y)/this.scale+this.center.lat};
  }
  change(factor,center) {
    this.zoom = Math.min(64,Math.max(1,this.zoom*factor));
    this.center = this.zoom===1 ? {lat:0,lon:0} : center || this.marker || this.model || this.center;
    this.draw();
  }
  draw() {
    const {canvas,ctx:c}=this;
    this.w=canvas.clientWidth;
    this.h=canvas.clientHeight;
    const dpr=Math.min(2,window.devicePixelRatio);
    canvas.width=this.w*dpr;
    canvas.height=this.h*dpr;
    c.scale(dpr,dpr);
    this.scale=Math.min(this.w/360,this.h/180)*this.zoom;
    c.fillStyle="#dbe9e7";
    c.fillRect(0,0,this.w,this.h);
    c.lineWidth=.6;
    c.strokeStyle="#b3cecc";
    for(let lon=-180;lon<=180;lon+=30) this.line({lon,lat:-90},{lon,lat:90});
    for(let lat=-90;lat<=90;lat+=30) this.line({lat,lon:-180},{lat,lon:180});
    c.fillStyle="#f5f5ec";
    c.strokeStyle="#91a49f";
    c.lineWidth=.65;
    for(const geom of Object.values(this.areas)) {
      const polys=geom.type==="Polygon"?[geom.coordinates]:geom.coordinates;
      for(const poly of polys) {
        c.beginPath();
        for(const ring of poly) {
          for(const [i,[lon,lat]] of ring.entries()) {
            const [x,y]=this.xy({lon,lat});
            if (i===0) c.moveTo(x,y); else c.lineTo(x,y);
          }
          c.closePath();
        }
        c.fill("evenodd"); c.stroke();
      }
    }
    for(const p of this.candidates) {
      const [s,w,n,e]=p.bounds;
      const [x,y]=this.xy({lon:w,lat:n});
      c.fillStyle="rgba(19,113,102,"+Math.min(.85,.16+p.mass*3)+")";
      c.fillRect(x,y,(e-w)*this.scale,(n-s)*this.scale);
      const [a,b]=this.xy(p);
      c.beginPath(); c.arc(a,b,2+Math.sqrt(p.mass)*17,0,Math.PI*2);
      c.fill(); c.strokeStyle="#17685d"; c.stroke();
    }
    if(this.truth && this.marker) {
      c.setLineDash([4,4]);c.strokeStyle="#bd5423";c.lineWidth=2;
      this.line(this.marker,this.truth);c.setLineDash([]);
    }
    this.dot(this.model,"#163b38",5);
    this.dot(this.marker,"#d76527",7);
    this.dot(this.truth,"#663da6",7,true);
  }
  line(a,b) {
    const c=this.ctx;
    c.beginPath(); c.moveTo(...this.xy(a)); c.lineTo(...this.xy(b)); c.stroke();
  }
  dot(p,color,r,diamond=false) {
    if(!p) return;
    const c=this.ctx, [x,y]=this.xy(p);
    c.fillStyle=color;c.strokeStyle="white";c.lineWidth=2;
    c.beginPath();
    if(diamond) {
      c.moveTo(x,y-r);c.lineTo(x+r,y);c.lineTo(x,y+r);c.lineTo(x-r,y);c.closePath();
    } else c.arc(x,y,r,0,Math.PI*2);
    c.fill();c.stroke();
  }
}
