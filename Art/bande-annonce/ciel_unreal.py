# Fabrique la voute de nuit de la bande-annonce dans le module Film de la copie de tournage (jamais dans le contenu du jeu).
#   UnrealEditor-Cmd.exe D:\Film\MobaArena\MobaArena.uproject -run=pythonscript -script="<ce fichier>" -AllowCommandletRendering
import unreal

IMAGE = r'D:\Film\ciel.png'
EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
outils = unreal.AssetToolsHelpers.get_asset_tools()

for n in ('T_Ciel', 'M_Ciel'):
    if EAL.does_asset_exist('/Film/' + n):
        EAL.delete_asset('/Film/' + n)

t = unreal.AssetImportTask()
for k, v in (('filename', IMAGE), ('destination_path', '/Film'), ('destination_name', 'T_Ciel'), ('automated', True), ('save', False), ('replace_existing', True)):
    t.set_editor_property(k, v)
outils.import_asset_tasks([t])
tex = EAL.load_asset('/Film/T_Ciel')
for k, v in (('compression_settings', unreal.TextureCompressionSettings.TC_BC7), ('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS), ('never_stream', True), ('srgb', True),
             ('address_x', unreal.TextureAddress.TA_MIRROR), ('address_y', unreal.TextureAddress.TA_CLAMP)):
    tex.set_editor_property(k, v)

m = outils.create_asset('M_Ciel', '/Film', unreal.Material, unreal.MaterialFactoryNew())
for k, v in (('shading_model', unreal.MaterialShadingModel.MSM_UNLIT), ('two_sided', True), ('is_sky', True)):
    m.set_editor_property(k, v)


def noeud(c, x, y, **p):
    e = MEL.create_material_expression(m, c, x, y)
    for k, v in p.items():
        e.set_editor_property(k, v)
    return e


obj = noeud(unreal.MaterialExpressionTextureObjectParameter, -900, 0, parameter_name='Image', texture=tex)
pos = noeud(unreal.MaterialExpressionWorldPosition, -900, 200)
cam = noeud(unreal.MaterialExpressionCameraPositionWS, -900, 300)
cap = noeud(unreal.MaterialExpressionScalarParameter, -900, 400, parameter_name='Cap', default_value=0.0)
force = noeud(unreal.MaterialExpressionScalarParameter, -900, 500, parameter_name='Force', default_value=1.0)
bas = noeud(unreal.MaterialExpressionScalarParameter, -900, 600, parameter_name='Bas', default_value=-7.0)
haut = noeud(unreal.MaterialExpressionScalarParameter, -900, 700, parameter_name='Haut', default_value=33.0)
c = noeud(unreal.MaterialExpressionCustom, -500, 200, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description='Voute')
c.set_editor_property('code', '''float3 D = normalize(P - C);
float U = (degrees(atan2(D.y, D.x)) - Cap) / 60.0 + 0.39;
float E = degrees(asin(clamp(D.z, -1.0, 1.0)));
float V = 1.0 - (E - Bas) / (Haut - Bas);
float3 X = Image.SampleLevel(ImageSampler, float2(U, clamp(V, 0.002, 0.998)), 0).rgb;
float3 Z = float3(0.006, 0.010, 0.026);
X = lerp(X, Z, smoothstep(Haut * 0.72, Haut * 1.02, E));
return X * Force;''')
entrees = []
for n in ('Image', 'P', 'C', 'Cap', 'Bas', 'Haut', 'Force'):
    i = unreal.CustomInput()
    i.set_editor_property('input_name', n)
    entrees.append(i)
c.set_editor_property('inputs', entrees)
for a, n in ((obj, 'Image'), (pos, 'P'), (cam, 'C'), (cap, 'Cap'), (bas, 'Bas'), (haut, 'Haut'), (force, 'Force')):
    print('LIEN', n, MEL.connect_material_expressions(a, '', c, n))
# La lumiere d'ambiance continue de lire l'ancien ciel : l'eclairage de la carte ne change pas
ancien = noeud(unreal.MaterialExpressionSkyAtmosphereViewLuminance, -500, 500)
choix = noeud(unreal.MaterialExpressionReflectionCapturePassSwitch, -200, 300)
print('NOMS', MEL.get_material_expression_input_names(choix))
print(MEL.connect_material_expressions(c, '', choix, 'Default'), MEL.connect_material_expressions(ancien, '', choix, 'Reflection'))
print(MEL.connect_material_property(choix, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR))
MEL.recompile_material(m)
for n in ('T_Ciel', 'M_Ciel'):
    print('GARDE', n, EAL.save_asset('/Film/' + n, False))
