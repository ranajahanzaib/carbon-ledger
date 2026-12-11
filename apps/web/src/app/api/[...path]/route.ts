import { NextRequest, NextResponse } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
const MAX_BODY_BYTES = 250_000;

async function forward(request: NextRequest): Promise<Response> {
  const path = request.nextUrl.pathname.replace(/^\/api\/?/, "");
  if (!(path === "health" || path === "ready" || path.startsWith("v1/"))) {
    return NextResponse.json(
      { error: { code: "NOT_FOUND", message: "Route not found." } },
      { status: 404, headers: { "cache-control": "no-store" } },
    );
  }
  const contentLength = Number(request.headers.get("content-length") ?? "0");
  if (contentLength > MAX_BODY_BYTES) {
    return NextResponse.json(
      {
        error: {
          code: "REQUEST_TOO_LARGE",
          message: "Request body exceeds the 250 KB limit.",
        },
      },
      { status: 413, headers: { "cache-control": "no-store" } },
    );
  }
  const origin = process.env.ANALYTICS_API_URL ?? "http://127.0.0.1:8000";
  let target: URL;
  try {
    target = new URL(`/${path}${request.nextUrl.search}`, origin);
  } catch {
    return NextResponse.json(
      {
        error: {
          code: "UPSTREAM_UNAVAILABLE",
          message: "Analytics service URL is invalid.",
        },
      },
      { status: 503, headers: { "cache-control": "no-store" } },
    );
  }
  const headers = new Headers();
  const contentType = request.headers.get("content-type");
  if (contentType) headers.set("content-type", contentType);
  headers.set(
    "x-request-id",
    request.headers.get("x-request-id") ?? crypto.randomUUID(),
  );
  try {
    const body =
      request.method === "GET" ? undefined : await request.arrayBuffer();
    if (body && body.byteLength > MAX_BODY_BYTES) {
      return NextResponse.json(
        {
          error: {
            code: "REQUEST_TOO_LARGE",
            message: "Request body exceeds the 250 KB limit.",
          },
        },
        { status: 413, headers: { "cache-control": "no-store" } },
      );
    }
    const upstream = await fetch(target, {
      method: request.method,
      headers,
      body,
      cache: "no-store",
      redirect: "manual",
      signal: AbortSignal.timeout(20_000),
    });
    const responseHeaders = new Headers({ "cache-control": "no-store" });
    const upstreamType = upstream.headers.get("content-type");
    const upstreamDisposition = upstream.headers.get("content-disposition");
    if (upstreamType) responseHeaders.set("content-type", upstreamType);
    if (upstreamDisposition)
      responseHeaders.set("content-disposition", upstreamDisposition);
    const requestId = upstream.headers.get("x-request-id");
    if (requestId) responseHeaders.set("x-request-id", requestId);
    return new Response(upstream.body, {
      status: upstream.status,
      headers: responseHeaders,
    });
  } catch {
    return NextResponse.json(
      {
        error: {
          code: "UPSTREAM_UNAVAILABLE",
          message: "Analytics service could not be reached.",
        },
      },
      { status: 502, headers: { "cache-control": "no-store" } },
    );
  }
}

export const GET = forward;
export const POST = forward;
