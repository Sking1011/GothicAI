"""Create local UE materials and the Niagara impact system in an empty checkout."""
import unreal as u

library = u.EditorAssetLibrary
edit = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
folder = '/Game/Falls'

noise = """
struct WaterNoise {
  float hash(float2 p) {
    float3 q=frac(p.xyx*float3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return frac((q.x+q.y)*q.z);
  }
  float n(float2 p) {
    float2 i=floor(p),f=frac(p); f=f*f*(3.-2.*f);
    return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),
                lerp(hash(i+float2(0,1)),hash(i+1.),f.x),f.y);
  }
} w;
"""
materials = {
    'Rock': """
float2 p=Coord*float2(4,8);
float a=w.n(p)*.49+w.n(p*3.)*.28+w.n(p*9.)*.14+w.n(p*23.)*.09;
float moss=smoothstep(.57,.74,w.n(Coord*2.)+.13*a);
float3 col=lerp(float3(.21,.195,.184),float3(.12,.17,.044),moss);
return float4(col*(.19+1.6*a*a),1.);
""",
    'Lake': """
float2 p=Coord*float2(28,66);
float a=w.n(p+Seconds*.85)+.43*w.n(p*2.7-Seconds*.57);
float light=.38+.48*w.n(Coord*2.+a*.22);
float3 col=lerp(float3(.018,.056,.075),float3(.073,.20,.215),light);
return float4(col*(.45+.73*a)+smoothstep(1.13,1.36,a)*.5,1.);
""",
    'Curtain': """
float layer=floor(Coord.y*.5);
float t=Coord.y-2.*layer;
float x=Coord.x;
float2 uv=float2(x+layer*7.,t*2.22-Seconds);
float2 p=uv*float2(21.,6.);
float wave=w.n(p*float2(.26,.64));
float ripple=w.n(p*float2(.84,1.7));
p.x+=.6*sin(t*9.+layer)+2.6*(wave-.5)+.72*(ripple-.5);
p.y+=.36*(ripple-.5);
float streak=w.n(p)*.54+w.n(p*float2(3.2,1.6))*.3+w.n(p*float2(9.,3.))*.16;
float breakup=w.n(p*float2(3.,7.));
float spray=w.n(p*float2(10.,19.));
float edge=smoothstep(.01,.17,min(x,1.-x)+.26*(streak-.48)+.09*(spray-.5));
float churn=streak+.36*(breakup-.5)+.32*(ripple-.5)+.23*(spray-.5);
float bubbles=smoothstep(.28,.92,churn+.075*t);
float3 color=lerp(float3(.044,.109,.154),float3(.88,.96,1.),bubbles);
float alpha=edge*(.07+.52*bubbles)*(.64+spray*.68);
return float4(color*17200.,alpha);
""",
    'Whitewater': """
float2 p=Coord*2.-1.;
float d=length(p);
float2 radial=normalize(p+1e-4);
float phase=frac(Seconds*.42);
float2 a=p*17.-radial*phase*4.;
float2 b=p*17.-radial*frac(phase+.5)*4.;
float blend=abs(phase*2.-1.);
float foam=lerp(w.n(a),w.n(b),blend);
float fine=lerp(w.n(a*4.2),w.n(b*4.2),blend);
float flecks=lerp(w.n(a*14.3),w.n(b*14.3),blend);
float mask=1.-smoothstep(.05,.94,d+.48*(foam-.5));
float detail=foam*.41+fine*.34+flecks*.25;
float coverage=smoothstep(.44,.67,detail+.25*(.72-d));
return float4(float3(.77,.90,.96)*18600.,mask*(.07+coverage*.79));
""",
    'Drop': """
float2 p=(Coord-.5)*float2(1.25,1.);
float d=length(p);
float2 cell=(p+.5)*4.;
float2 jitter=float2(w.hash(floor(cell)),w.hash(floor(cell)+7.));
float flecks=1.-smoothstep(.04,.23,length(frac(cell)-.25-.5*jitter));
float alpha=.36*(1.-smoothstep(.02,.17,d))+.56*flecks*(1.-smoothstep(.12,.49,d));
return float4(float3(.79,.91,1.)*22000.,alpha);
"""
}

for name, code in materials.items():
    material = tools.create_asset(name, folder, u.Material, u.MaterialFactoryNew())
    if not material:
        raise RuntimeError('Expected an empty Falls content directory')
    translucent = name in ('Curtain', 'Whitewater', 'Drop')
    material.set_editor_property('two_sided', True)
    if translucent:
        material.set_editor_property('blend_mode', u.BlendMode.BLEND_TRANSLUCENT)
        material.set_editor_property('shading_model', u.MaterialShadingModel.MSM_UNLIT)
    if name == 'Drop':
        edit.set_material_usage(material, u.MaterialUsage.MATUSAGE_NIAGARA_SPRITES)
    node = edit.create_material_expression(material, u.MaterialExpressionCustom, -500, 0)
    node.set_editor_property('output_type', u.CustomMaterialOutputType.CMOT_FLOAT4)
    node.set_editor_property('code', noise+code)
    inputs = []
    for pin in ('Coord', 'Seconds'):
        item = u.CustomInput()
        item.set_editor_property('input_name', pin)
        inputs.append(item)
    node.set_editor_property('inputs', inputs)
    for pin, cls, y in [('Coord', u.MaterialExpressionTextureCoordinate, 0), ('Seconds', u.MaterialExpressionTime, 240)]:
        source = edit.create_material_expression(material, cls, -800, y)
        if not edit.connect_material_expressions(source, '', node, pin):
            raise RuntimeError('Could not bind '+pin)
    for alpha in ([False, True] if translucent else [False]):
        mask = edit.create_material_expression(material, u.MaterialExpressionComponentMask, -220, 200*int(alpha))
        for channel in 'rgba':
            mask.set_editor_property(channel, (channel == 'a') == alpha)
        prop = u.MaterialProperty.MP_BASE_COLOR
        if translucent:
            prop = u.MaterialProperty.MP_OPACITY if alpha else u.MaterialProperty.MP_EMISSIVE_COLOR
        if not edit.connect_material_expressions(node, '', mask, '') or not edit.connect_material_property(mask, '', prop):
            raise RuntimeError('Could not bind material output')
    edit.recompile_material(material)
    if not library.save_loaded_asset(material, False):
        raise RuntimeError('Could not save '+name)

# Commandlets may start with an empty registry for plugin content.
path = '/Niagara/DefaultAssets/Templates/Systems/FountainLightweight'
template = u.load_object(None, path+'.FountainLightweight')
if not isinstance(template, u.NiagaraSystem):
    raise RuntimeError('Expected the Niagara system template')
spray = tools.duplicate_asset('Spray', folder, template)
if not spray:
    raise RuntimeError('Niagara lightweight emitter template missing')
renderers = [x for x in u.ObjectIterator(u.NiagaraSpriteRendererProperties) if x.get_path_name().startswith(spray.get_path_name())]
if not renderers:
    raise RuntimeError('Niagara impact needs a sprite renderer')
for renderer in renderers:
    renderer.set_editor_property('material', library.load_asset(folder+'/Drop'))
if not library.save_loaded_asset(spray, False):
    raise RuntimeError('Cannot save Niagara system')
u.log('Falls59 materials and Niagara renderers ready: '+str(len(renderers)))
