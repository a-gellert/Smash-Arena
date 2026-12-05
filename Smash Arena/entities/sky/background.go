components {
  id: "script"
  component: "/entities/sky/background.script"
}
embedded_components {
  id: "sprite"
  type: "sprite"
  data: "default_animation: \"battle_sky\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "size {\n"
  "  x: 1080.0\n"
  "  y: 1920.0\n"
  "}\n"
  "size_mode: SIZE_MODE_MANUAL\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/sky.atlas\"\n"
  "}\n"
  ""
  position {
    z: -0.99
  }
}
