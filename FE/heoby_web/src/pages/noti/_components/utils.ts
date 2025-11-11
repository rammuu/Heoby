type LevelStyle = {
  badge: string;
};

const LEVEL_STYLES: Record<string, LevelStyle> = {
  긴급: {
    badge: "border-red-200 bg-red-300 text-red-600",
  },
  주의: {
    badge: "border-amber-200 bg-amber-300 text-amber-600",
  },
  정보: {
    badge: "border-emerald-200 bg-emerald-50 text-emerald-600",
  },
  default: {
    badge: "border-gray-200 bg-gray-50 text-gray-600",
  },
};

export function getLevelStyle(level: string): LevelStyle {
  return LEVEL_STYLES[level] ?? LEVEL_STYLES.default;
}

export function getTypeIcon(type: string) {
  if (!type) {
    return "🔔";
  }

  if (type.includes("침입") || type.includes("경보")) {
    return "🚨";
  }

  if (type.includes("고장") || type.includes("오류") || type.includes("장애")) {
    return "🛠️";
  }

  if (type.includes("화재") || type.includes("연기") || type.includes("온도")) {
    return "🔥";
  }

  if (type.includes("동물") || type.includes("조류")) {
    return "🦉";
  }

  return "🔔";
}
