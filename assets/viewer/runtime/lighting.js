// The diffuse channel includes the texture, vertex colors and deliberate pigment.
// Keep it independent of view, pose, environment and specular glints on painted skin.
export function inspectionSurface(mesh, stableMaterials = []) {
  mesh.castShadow = mesh.receiveShadow = false;
  for (const material of [mesh.material].flat()) {
    if (!material || !stableMaterials.includes(material.name)) continue;
    material.customProgramCacheKey = () => "forge-painted-skin-v1";
    material.onBeforeCompile = shader => {
      const output = "#include <opaque_fragment>";
      if (!shader.fragmentShader.includes(output)) throw Error("Unsupported skin shader");
      shader.fragmentShader = shader.fragmentShader.replace(output,
        "outgoingLight = diffuseColor.rgb * vec3(1.08, 1.12, 1.15);\n" + output);
    };
  }
}
