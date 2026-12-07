// 回放页的中文名称表：模块名 + 参数名。没收录的参数显示原名。
const ZH_MODULES = {
  colorbalancergb: '色彩平衡 rgb', exposure: '曝光', agx: 'AgX 影调映射', sigmoid: 'sigmoid 影调映射',
  filmicrgb: 'filmic rgb 影调映射', channelmixerrgb: '色彩校准', colorequal: '颜色均衡', rgbcurve: 'rgb 曲线',
  rgblevels: 'rgb 色阶', toneequal: '影调均衡', bilat: '局部对比度', grain: '颗粒', vignette: '暗角',
  lut3d: '3D LUT', temperature: '白平衡', colorzones: '色彩分区', splittoning: '分离色调', basecurve: '基础曲线',
  hazeremoval: '去雾', velvia: 'velvia 饱和度', vibrance: '鲜艳度', colorcorrection: '色彩校正',
  monochrome: '单色', highlights: '高光重建', crop: '裁切', lens: '镜头校正', denoiseprofile: '降噪', sharpen: '锐化',
};

const ZH_COLORS = { red: '红', orange: '橙', yellow: '黄', green: '绿', cyan: '青', blue: '蓝', lavender: '淡紫', magenta: '品红' };
const ZH_ZONES = { shadows: '阴影', midtones: '中间调', highlights: '高光', global: '全局' };

const ZH_PARAMS = {
  colorbalancergb: {
    hue_angle: '色相偏移', vibrance: '鲜艳度', contrast: '对比度', chroma_global: '全局色度',
    saturation_global: '全局饱和度', brilliance_global: '全局明亮度',
    shadows_weight: '阴影衰减', highlights_weight: '高光衰减', white_fulcrum: '白色支点',
    mask_grey_fulcrum: '蒙版中灰支点', grey_fulcrum: '对比度中灰支点', saturation_formula: '饱和度算法',
  },
  exposure: {
    exposure: '曝光量 (EV)', black: '黑电平校正', mode: '模式', compensate_exposure_bias: '补偿相机曝光偏差',
    compensate_hilite_pres: '补偿高光保护', deflicker_percentile: '防闪烁百分位', deflicker_target_level: '防闪烁目标',
  },
  sigmoid: {
    middle_grey_contrast: '对比度', contrast_skewness: '偏斜', display_white_target: '目标白', display_black_target: '目标黑',
    color_processing: '色彩处理方式', hue_preservation: '保持色相', purity: '恢复纯度', base_primaries: '基准原色',
    red_inset: '红色衰减', red_rotation: '红色旋转', green_inset: '绿色衰减', green_rotation: '绿色旋转',
    blue_inset: '蓝色衰减', blue_rotation: '蓝色旋转',
  },
  agx: {
    look_lift: '提升 (lift)', look_slope: '斜率 (slope)', look_brightness: '亮度', look_saturation: '饱和度',
    look_original_hue_mix_ratio: '保持色相', range_black_relative_ev: '黑点相对曝光', range_white_relative_ev: '白点相对曝光',
    dynamic_range_scaling: '动态范围缩放', curve_pivot_x: '支点相对曝光', curve_pivot_y_linear_output: '支点目标输出',
    curve_contrast_around_pivot: '对比度', curve_linear_ratio_below_pivot: '趾部起点', curve_linear_ratio_above_pivot: '肩部起点',
    curve_toe_power: '趾部力度', curve_shoulder_power: '肩部力度', curve_gamma: '曲线 gamma',
    curve_target_display_black_ratio: '目标黑', curve_target_display_white_ratio: '目标白', hdr_purity: 'HDR 纯度',
    master_outset_ratio: '整体纯度提升', master_unrotation_ratio: '整体反向旋转',
  },
  colorequal: {
    threshold: '饱和度阈值', smoothing_hue: '色相曲线平滑', contrast: '对比度', white_level: '白色电平',
    chroma_size: '色相分析半径', param_size: '作用半径', use_filter: '导向滤波', hue_shift: '节点位置',
  },
  grain: { strength: '强度', scale: '粗细', midtones_bias: '中间调偏重', channel: '通道' },
  vignette: {
    scale: '衰减起点', falloff_scale: '衰减半径', brightness: '亮度', saturation: '饱和度',
    whratio: '宽高比', shape: '形状', autoratio: '自动比例', center: '中心',
  },
};

function zhModule(op) { return ZH_MODULES[op] || op; }

function zhParam(op, p) {
  const fixed = ZH_PARAMS[op] && ZH_PARAMS[op][p];
  if (fixed) return fixed;
  let m;
  if (op === 'colorbalancergb') {
    if ((m = p.match(/^(shadows|midtones|highlights|global)_([YCH])$/)))
      return `${ZH_ZONES[m[1]]} · ${{ Y: '亮度', C: '色度', H: '色相' }[m[2]]}`;
    if ((m = p.match(/^(chroma|saturation|brilliance)_(shadows|midtones|highlights|global)$/)))
      return `${ZH_ZONES[m[2]]} · ${{ chroma: '色度', saturation: '饱和度', brilliance: '明亮度' }[m[1]]}`;
  }
  if (op === 'colorequal' && (m = p.match(/^(sat|hue|bright)_(\w+)$/)) && ZH_COLORS[m[2]])
    return `${ZH_COLORS[m[2]]} · ${{ sat: '饱和度', hue: '色相', bright: '亮度' }[m[1]]}`;
  if ((m = p.match(/^(red|green|blue)_(inset|rotation|outset|unrotation)$/)))
    return `${ZH_COLORS[m[1]]}色${{ inset: '衰减', rotation: '旋转', outset: '纯度提升', unrotation: '反向旋转' }[m[2]]}`;
  return null;
}

// 色相类参数加 ° 单位
function zhUnit(op, p) {
  if (op === 'colorbalancergb' && /_H$|^hue_angle$/.test(p)) return '°';
  return '';
}
