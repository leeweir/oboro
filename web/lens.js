import {Stat,Action} from './schema.js'
import * as T from 'three'

/** One linear HDR render followed by a depth-aware lens pass. */
export function film(renderer,small){
  // A single cheap monochrome pass even when full HDR is unavailable.
  const hdr=renderer.extensions.has('EXT_color_buffer_float')&&!(small&&navigator.deviceMemory<6)
  const image=new T.WebGLRenderTarget(8,8,{
    type:hdr?T.HalfFloatType:T.UnsignedByteType,format:T.RGBAFormat,depthBuffer:true,
    depthTexture:new T.DepthTexture(8,8,T.UnsignedIntType),
    samples:small?0:Math.min(renderer.capabilities.maxSamples,4),
    generateMipmaps:hdr,minFilter:hdr?T.LinearMipmapLinearFilter:T.LinearFilter,magFilter:T.LinearFilter
  })
  const u={frame:{value:image.texture},z:{value:image.depthTexture},clipPlanes:{value:new T.Vector2()},
           look:{value:new T.Vector4()},crush:{value:new T.Vector4()},fx:{value:new T.Vector4()},tick:{value:0}}
  const lens=new T.ShaderMaterial({
    uniforms:u,depthTest:false,depthWrite:false,
    vertexShader:'varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:String.raw `
    varying vec2 st;
    uniform sampler2D frame,z;
    uniform vec2 clipPlanes;
    uniform vec4 look,crush,fx;
    uniform float tick;
    float grain(vec2 p){
      return fract(52.982*fract(dot(p,vec2(.06711056,.00583715)))+tick*12.39)-.5;
    }
    vec3 filmic(vec3 x){
      // Soft shoulder for emissive cores, gentle lifted shadows for the indigo blue hour.
      x=max(vec3(0.),x-.0024);
      vec3 soft=x*(1.+.34*x)/(1.+.73*x);
      return mix(soft,vec3(1.)-.195*exp(-2.6*max(x-1.,.0)),smoothstep(.89,2.23,x));
    }
    void main(){
      vec2 q=st-.5;
      float dep=texture2D(z,st).x;
      float n=clipPlanes.x,f=clipPlanes.y;
      float distanceToPlane=n*f/max(n,f-dep*(f-n));
      float CoC=abs(1.-look.x/max(.005,distanceToPlane));
      float blur=look.y*smoothstep(.173,.92,CoC);
      float L=blur*3.25;
      vec3 sharp=textureLod(frame,st,L).rgb;
      vec3 b=textureLod(frame,st,2.75).rgb;
      vec3 glow=textureLod(frame,st,4.3).rgb;
      vec3 broad=textureLod(frame,st,5.6).rgb;
      vec3 c=sharp;
      c+=.092*max(b-.34,.0)+.125*max(glow-.204,.0)+.134*max(broad-.22,.0);
      if(fx.y>.001||fx.x>.001){
        vec2 shift=q*dot(q,q)*(fx.y*.052+fx.x*.038);
        float split=clamp(fx.y*.62+fx.x*.5,.0,.85);
        c.r=mix(c.r,textureLod(frame,st+shift,1.1).r,split);
        c.b=mix(c.b,textureLod(frame,st-shift,1.1).b,split);
      }
      if(look.z>.01){
        vec2 offset=q*look.z*.031;
        c=mix(c,(textureLod(frame,st-offset*.38,.6).rgb+textureLod(frame,st-offset,1.7).rgb)*.5,look.z*.26);
        c.r+=look.z*max(.0,textureLod(frame,st+offset*.15,1.).r-sharp.r)*.33;
        c.b+=look.z*max(.0,textureLod(frame,st-offset*.15,1.).b-sharp.b)*.39;
      }
      float lum=dot(c,vec3(.2126,.7152,.0722));
      vec3 cool=vec3(.003,.013,.025)*(1.-smoothstep(.021,.141,lum));
      c=(c+cool*.29)*mix(vec3(.931,.986,1.028),vec3(1.074,1.029,.983),smoothstep(.12,.61,lum));
      c=mix(vec3(lum),c,1.061);
      c*=1.-.308*smoothstep(.09,.51,dot(q,q));
      c=filmic(c*1.071);
      if(crush.x>.001){
        float l=dot(c,vec3(.285,.625,.09));
        float sumi=smoothstep(.049,.442,l);
        vec3 ink=mix(vec3(.005,.011,.02),vec3(.965,.917,.772),sumi);
        float red=smoothstep(.186,.493,c.r-c.g*1.51-c.b*.19);
        ink=mix(ink,vec3(.81,.019,.005),red);
        c=mix(c,ink,crush.x);
      }
      c+=vec3(.157,.252,.309)*look.w;
      if(fx.w>.001)c+=vec3(1.,.955,.84)*fx.w*mix(.55,.92,smoothstep(.0,.34,dot(q,q)));
      if(fx.z>.001){
        float rim=1.-smoothstep(.04,.4,dot(q,q));
        float ink=dot(c,vec3(.31,.58,.11));
        c=mix(c,vec3(ink)*vec3(.9,.96,1.05),fx.z*(1.-rim)*.16);
        c*=mix(1.,.76,fx.z*(1.-rim));
      }
      if(crush.y>.001){
        float sumi=dot(c,vec3(.272,.654,.074));
        vec3 gray=vec3(smoothstep(.016,.838,sumi)*.912+.022);
        c=mix(c,gray,crush.y);
      }
      c+=grain(gl_FragCoord.xy)*(.0014+lum*.0061);
      gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
    }`
  })
  const plane=new T.Mesh(new T.PlaneGeometry(2,2),lens)
  plane.frustumCulled=false
  const ortho=new T.OrthographicCamera(-1,1,1,-1,0,1)
  const size=new T.Vector2()
  return (scene,cam,s,photo,motion=1)=>{
    if(!hdr&&s[Stat.Monochrome]<.001){renderer.render(scene,cam);return}
    renderer.getDrawingBufferSize(size)
    if(image.width!==size.x||image.height!==size.y){
      image.setSize(size.x,size.y)
    }
    const move=photo?0:motion
    const calm=document.body.classList.contains('calm-flash')
    u.clipPlanes.value.set(cam.near,cam.far)
    const finish=s[Stat.EndTime],parry=Math.min(1,s[Stat.ParryFlash]/.612)
    const warp=photo?0:Math.max(s[Stat.PlayerAction]===Action.Art?Math.sin(Math.PI*s[Stat.PlayerProgress]):0,parry*.82*move)
    const hit=Math.min(1,Math.max(0,s[Stat.PlayerFlash],s[Stat.BossFlash])*3.6)*move
    const final=s[Stat.LastStand]?s[Stat.Monochrome]*move:0
    const cut=s[Stat.LastStand]?s[Stat.FinalTime]-s[Stat.FinalImpact]:9
    const flash=Math.min(1,(parry*.62+(cut>-.035&&cut<.2?Math.max(0,1-Math.abs(cut)/.115)*.78:0))*move)*(calm?.32:1)
    u.tick.value=s[Stat.Clock]
    u.fx.value.set(parry*move*(calm?.4:1),hit*(calm?.45:1),final,flash)
    u.look.value.set(s[Stat.FocusDistance]+cam.userData.dolly,s[Stat.Bars]*(s[Stat.ChangeTime]||s[Stat.EndTime]?.816:.89),warp,
      Math.max(0,(parry-.78)*3.47)*move)
    u.crush.value.x=finish&&s[Stat.Result]>0?1-T.MathUtils.smoothstep(finish,.44,.749):0
    u.crush.value.y=s[Stat.Monochrome]
    renderer.setRenderTarget(image)
    renderer.render(scene,cam)
    renderer.setRenderTarget(null)
    renderer.render(plane,ortho)
  }
}
