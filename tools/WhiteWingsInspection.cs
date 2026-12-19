// Import the native HE90 fit sheet exported by preview_winged_helmet_fits.py.
// Copy to Assets/WhiteWings/Editor and run -executeMethod WhiteWingsInspection.Build.
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class WhiteWingsInspection
{
    const string Root = "Assets/WhiteWings/";
    public static void Build()
    {
        var asset = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "white-wings.fbx");
        var metal = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "humch0301.bmp");
        var shader = Shader.Find("Universal Render Pipeline/Lit");
        if (!asset || !metal || !shader) throw new System.Exception("Missing fit sheet, plate bitmap or URP");
        // A batch editor starts with an unsaved, untitled scene.
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,
            Application.isBatchMode ? NewSceneMode.Single : NewSceneMode.Additive);
        var fits = (GameObject)PrefabUtility.InstantiatePrefab(asset, scene);
        var parts = fits.GetComponentsInChildren<MeshFilter>();
        if (parts.Length != 24 || parts.Any(p => p.sharedMesh.triangles.Length >= 4096 * 3))
            throw new System.Exception("Unexpected Classic helmet count or topology");
        // Preserve the native actor's skin materials instead of painting its face metal.
        Material Resolve(Material slot)
        {
            string name = slot.name.Replace("Native ", "").Split('.')[0].ToLowerInvariant();
            var texture = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + name + ".bmp");
            if (!texture) throw new System.Exception("Missing native bitmap for " + slot.name);
            var path = Root + name + ".mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!material)
            {
                material = new Material(shader);
                AssetDatabase.CreateAsset(material, path);
            }
            material.SetTexture("_BaseMap", texture);
            material.SetFloat("_Smoothness", .18f);
            material.SetFloat("_Cull", (float)UnityEngine.Rendering.CullMode.Back);
            EditorUtility.SetDirty(material);
            return material;
        }
        foreach (var part in parts)
        {
            part.gameObject.layer = 30;
            var renderer = part.GetComponent<MeshRenderer>();
            var slots = renderer.sharedMaterials.Select(Resolve).ToArray();
            if (slots.Length < 2 || !slots.Any(m => m.GetTexture("_BaseMap") == metal)
                || !slots.Any(m => m.GetTexture("_BaseMap") != metal))
                throw new System.Exception("Missing face or plate on " + part.name);
            renderer.sharedMaterials = slots;
        }
        AssetDatabase.SaveAssets();
        // Keep lighting and camera inside the separate inspection scene.
        var cam = new GameObject("White wings camera").AddComponent<Camera>();
        var light = new GameObject("Key").AddComponent<Light>();
        var fill = new GameObject("Fill").AddComponent<Light>();
        foreach (var go in new[] {cam.gameObject,light.gameObject,fill.gameObject})
            UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(go, scene);
        light.type = fill.type = LightType.Directional;
        light.intensity = .78f;
        fill.intensity = .32f;
        light.transform.rotation = Quaternion.Euler(30,150,0);
        fill.transform.rotation = Quaternion.Euler(-12,225,0);
        cam.cullingMask = light.cullingMask = fill.cullingMask = 1 << 30;
        cam.orthographic = true;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(.08f,.10f,.13f);
        var halfElf = parts.Single(p => p.name.StartsWith("HAM "));
        var focus = halfElf.GetComponent<Renderer>().bounds;
        cam.orthographicSize = focus.size.y * .60f;
        cam.transform.position = focus.center + Vector3.forward * 5;
        cam.transform.LookAt(focus.center);
        var previous = RenderTexture.active;
        var target = new RenderTexture(900,1000,24);
        var image = new Texture2D(900,1000,TextureFormat.RGB24,false);
        // Avoid stale URP material bindings across skin and metal in batch captures.
        bool batching = UnityEngine.Rendering.GraphicsSettings.useScriptableRenderPipelineBatching;
        try {
            UnityEngine.Rendering.GraphicsSettings.useScriptableRenderPipelineBatching = false;
            cam.targetTexture = target;
            cam.Render();
            cam.Render();
            RenderTexture.active = target;
            image.ReadPixels(new Rect(0,0,900,1000),0,0);
            image.Apply();
            File.WriteAllBytes(Root+"half-elf.png",image.EncodeToPNG());
        } finally {
            UnityEngine.Rendering.GraphicsSettings.useScriptableRenderPipelineBatching = batching;
            RenderTexture.active = previous;
            cam.targetTexture = null;
            Object.DestroyImmediate(image);
            Object.DestroyImmediate(target);
        }
        if (!EditorSceneManager.SaveScene(scene,Root+"WhiteWings.unity"))
            throw new System.Exception("Cannot save inspection scene");
        AssetDatabase.SaveAssets();
        Debug.Log($"White wings verified {parts.Length} heads, {halfElf.name}, {Application.unityVersion}");
    }
}
