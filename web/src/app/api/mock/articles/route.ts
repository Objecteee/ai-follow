import { NextResponse } from "next/server";
import { getArticles } from "@/data/articles";

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const page = Number(searchParams.get("page") ?? "1");
  const limit = Number(searchParams.get("limit") ?? "12");

  const result = await getArticles(page, limit);
  return NextResponse.json(result);
}
