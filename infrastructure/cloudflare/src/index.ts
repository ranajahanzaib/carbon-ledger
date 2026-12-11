interface Env {
  ANALYTICS_ORIGIN?: string;
}

const JSON_HEADERS = {
  "content-type": "application/json; charset=utf-8",
  "cache-control": "no-store",
};

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const requestId = crypto.randomUUID();
    const url = new URL(request.url);
    if (
      !url.pathname.startsWith("/v1/") &&
      url.pathname !== "/health" &&
      url.pathname !== "/ready"
    ) {
      return Response.json(
        {
          error: { code: "NOT_FOUND", message: "Route not found." },
          request_id: requestId,
        },
        { status: 404, headers: JSON_HEADERS },
      );
    }
    if (!["GET", "POST"].includes(request.method)) {
      return Response.json(
        {
          error: { code: "METHOD_NOT_ALLOWED", message: "Method not allowed." },
          request_id: requestId,
        },
        { status: 405, headers: { ...JSON_HEADERS, allow: "GET, POST" } },
      );
    }
    let origin: URL;
    try {
      origin = new URL(env.ANALYTICS_ORIGIN ?? "");
    } catch {
      return Response.json(
        {
          error: {
            code: "UPSTREAM_UNAVAILABLE",
            message: "Analytics service is not configured.",
          },
          request_id: requestId,
        },
        { status: 503, headers: JSON_HEADERS },
      );
    }
    if (origin.protocol !== "https:" && origin.hostname !== "localhost") {
      return Response.json(
        {
          error: {
            code: "UPSTREAM_UNAVAILABLE",
            message: "Analytics origin must use HTTPS.",
          },
        },
        { status: 503, headers: JSON_HEADERS },
      );
    }
    const upstreamUrl = new URL(url.pathname + url.search, origin);
    try {
      const headers = new Headers(request.headers);
      headers.delete("host");
      headers.set("x-request-id", requestId);
      const upstream = await fetch(
        new Request(upstreamUrl, {
          method: request.method,
          headers,
          body: request.method === "GET" ? undefined : request.body,
          redirect: "manual",
        }),
      );
      const responseHeaders = new Headers(upstream.headers);
      responseHeaders.set("x-request-id", requestId);
      responseHeaders.set("cache-control", "no-store");
      return new Response(upstream.body, {
        status: upstream.status,
        headers: responseHeaders,
      });
    } catch {
      return Response.json(
        {
          error: {
            code: "UPSTREAM_UNAVAILABLE",
            message: "Analytics service could not be reached.",
          },
          request_id: requestId,
        },
        { status: 502, headers: JSON_HEADERS },
      );
    }
  },
} satisfies ExportedHandler<Env>;
