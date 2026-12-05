components {
  id: "unit"
  component: "/entities/unit/unit.script"
}
components {
  id: "trail"
  component: "/entities/particle/trail.particlefx"
  position {
    z: -1.0
  }
}
embedded_components {
  id: "collisionobject"
  type: "collisionobject"
  data: "type: COLLISION_OBJECT_TYPE_DYNAMIC\n"
  "mass: 1.0\n"
  "friction: 0.0\n"
  "restitution: 1.0\n"
  "group: \"unit\"\n"
  "mask: \"unit\"\n"
  "mask: \"wall\"\n"
  "embedded_collision_shape {\n"
  "  shapes {\n"
  "    shape_type: TYPE_SPHERE\n"
  "    position {\n"
  "    }\n"
  "    rotation {\n"
  "    }\n"
  "    index: 0\n"
  "    count: 1\n"
  "  }\n"
  "  data: 32.0\n"
  "}\n"
  "linear_damping: 0.8\n"
  "angular_damping: 1.0\n"
  "locked_rotation: true\n"
  ""
}
embedded_components {
  id: "damage_factory"
  type: "factory"
  data: "prototype: \"/entities/damage_text/damage_text.go\"\n"
  ""
}
embedded_components {
  id: "shadow"
  type: "sprite"
  data: "default_animation: \"contact_shadow\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    y: -5.0
    z: 0.02
  }
  scale {
    x: 0.56
    y: 0.52
  }
}
embedded_components {
  id: "platform"
  type: "sprite"
  data: "default_animation: \"blue_platform\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    z: 0.18
  }
  scale {
    x: 0.5
    y: 0.5
  }
}
embedded_components {
  id: "hp_arc"
  type: "sprite"
  data: "default_animation: \"pixel\"\n"
  "material: \"/assets/materials/hp_arc.material\"\n"
  "size {\n"
  "  x: 92.0\n"
  "  y: 92.0\n"
  "}\n"
  "size_mode: SIZE_MODE_MANUAL\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    z: 0.95
  }
}
embedded_components {
  id: "level_aura"
  type: "sprite"
  data: "default_animation: \"level_aura\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "size {\n"
  "  x: 84.0\n"
  "  y: 84.0\n"
  "}\n"
  "size_mode: SIZE_MODE_MANUAL\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    z: 0.05
  }
}
embedded_components {
  id: "sprite"
  type: "sprite"
  data: "default_animation: \"monk\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/units.atlas\"\n"
  "}\n"
  ""
  position {
    z: 0.23
  }
  scale {
    x: 0.185
    y: 0.185
  }
}
embedded_components {
  id: "eye_l_bg"
  type: "sprite"
  data: "default_animation: \"eye_sclera\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    x: -4.0
    y: 1.0
    z: 0.25
  }
  scale {
    x: 0.058
    y: 0.062
  }
}
embedded_components {
  id: "eye_r_bg"
  type: "sprite"
  data: "default_animation: \"eye_sclera\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    x: 4.0
    y: 1.0
    z: 0.25
  }
  scale {
    x: 0.058
    y: 0.062
  }
}
embedded_components {
  id: "eye_l_pupil"
  type: "sprite"
  data: "default_animation: \"eye_pupil\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    x: -4.0
    y: 1.0
    z: 0.26
  }
  scale {
    x: 0.072
    y: 0.072
  }
}
embedded_components {
  id: "eye_r_pupil"
  type: "sprite"
  data: "default_animation: \"eye_pupil\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    x: 4.0
    y: 1.0
    z: 0.26
  }
  scale {
    x: 0.072
    y: 0.072
  }
}
embedded_components {
  id: "eye_l_hit"
  type: "sprite"
  data: "default_animation: \"eye_hit_x\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    x: -4.0
    y: 1.0
    z: 0.27
  }
  scale {
    x: 0.078
    y: 0.078
  }
}
embedded_components {
  id: "eye_r_hit"
  type: "sprite"
  data: "default_animation: \"eye_hit_x\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    x: 4.0
    y: 1.0
    z: 0.27
  }
  scale {
    x: 0.078
    y: 0.078
  }
}
embedded_components {
  id: "outline"
  type: "sprite"
  data: "default_animation: \"path59\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/assets/atlas/gui.atlas\"\n"
  "}\n"
  ""
  position {
    z: 0.1
  }
  scale {
    x: 0.62
    y: 0.62
  }
}
embedded_components {
  id: "effect"
  type: "sprite"
  data: "default_animation: \"ui_circle_64\"\n"
  "material: \"/builtins/materials/sprite.material\"\n"
  "textures {\n"
  "  sampler: \"texture_sampler\"\n"
  "  texture: \"/druid/druid.atlas\"\n"
  "}\n"
  ""
  position {
    z: 0.9
  }
}
embedded_components {
  id: "effect_one_shot_factory"
  type: "factory"
  data: "prototype: \"/entities/particle/one_shot.go\"\n"
  ""
}
embedded_components {
  id: "effect_constant_factory"
  type: "factory"
  data: "prototype: \"/entities/particle/constant.go\"\n"
  ""
}
embedded_components {
  id: "effect_trail_factory"
  type: "factory"
  data: "prototype: \"/entities/particle/trail.go\"\n"
  ""
}
