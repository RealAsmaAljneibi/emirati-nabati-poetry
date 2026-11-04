import type { AnyResult } from "./types";

/**
 * Dev-only preview. Reads ui/dev-fixtures/*.json, which ships empty: fixtures must come from real engine runs on
 * corpus records. Returns [] in production builds, where the toggle is not shown.
 */
export interface DevFixture {
  name: string;
  text: string;
  result: AnyResult;
}

export function loadDevFixtures(): DevFixture[] {
  if (!import.meta.env.DEV) return [];
  const files = import.meta.glob("../../dev-fixtures/*.json", { eager: true, import: "default" });
  return Object.entries(files).map(([path, value]) => {
    const fx = value as Omit<DevFixture, "name">;
    return { name: path.split("/").pop() ?? path, text: fx.text, result: fx.result };
  });
}
