// Import the native HE90 fit sheet exported by preview_winged_helmet_fits.py.
// Copy to Assets/DawnMask/Editor and run -executeMethod DawnMaskInspection.Build.
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class DawnMaskInspection
{
    const string Root = "Assets/DawnMask/";
    public static void Build()
    {
        var asset = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "dawn-fits.fbx");
        var metal = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "humch0301.bmp");
        var shader = Shader.Find("Universal Render Pipeline/Lit");
        if (!asset || !metal || !shader) throw new System.Exception("Missing fit sheet, plate bitmap or URP");
        // A batch editor starts with an unsaved, untitled scene.
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,
            Application.isBatchMode ? NewSceneMode.Single : NewSceneMode.Additive);
        var fits = (GameObject)PrefabUtility.InstantiatePrefab(asset, scene);
        var parts = fits.GetComponentsInChildren<MeshFilter>();
        if (parts.Length != 24 || parts.Any(p => p.sharedMesh.triangles.Length != 3440 * 3))
            throw new System.Exception("Unexpected Classic helmet count or topology");
        var mat = AssetDatabase.LoadAssetAtPath<Material>(Root + "Dawn.mat");
        if (!mat) {
            mat = new Material(shader);
            AssetDatabase.CreateAsset(mat, Root + "Dawn.mat");
        }
        mat.SetTexture("_BaseMap",metal);
        mat.SetFloat("_Smoothness",.25f);
        EditorUtility.SetDirty(mat);
        foreach (var part in parts) {
            part.gameObject.layer = 30;
            part.GetComponent<MeshRenderer>().sharedMaterials = Enumerable.Repeat(mat,part.sharedMesh.subMeshCount).ToArray();
        }
        // Keep lighting and camera inside the separate inspection scene.
        var cam = new GameObject("Dawn mask camera").AddComponent<Camera>();
        var light = new GameObject("Key").AddComponent<Light>();
        var fill = new GameObject("Fill").AddComponent<Light>();
        foreach (var go in new[] {cam.gameObject,light.gameObject,fill.gameObject})
            UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(go, scene);
        light.type = fill.type = LightType.Directional;
        light.intensity = 1.15f;
        fill.intensity = .55f;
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
        try {
            cam.targetTexture = target;
            cam.Render();
            RenderTexture.active = target;
            image.ReadPixels(new Rect(0,0,900,1000),0,0);
            image.Apply();
            File.WriteAllBytes(Root+"half-elf.png",image.EncodeToPNG());
        } finally {
            RenderTexture.active = previous;
            cam.targetTexture = null;
            Object.DestroyImmediate(image);
            Object.DestroyImmediate(target);
        }
        if (!EditorSceneManager.SaveScene(scene,Root+"DawnMask.unity"))
            throw new System.Exception("Cannot save inspection scene");
        AssetDatabase.SaveAssets();
        Debug.Log($"Dawn mask verified {parts.Length} heads, {halfElf.name}, {Application.unityVersion}");
    }
}
