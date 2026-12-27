import {
  CheckCircle2,
  XCircle,
  Wrench,
} from "lucide-react";

import type {
  ToolTrace as ToolTraceData,
} from "../types";

interface ToolTraceProps {
  traces: ToolTraceData[];
  latency?: number;
}

export default function ToolTrace({
  traces,
  latency,
}: ToolTraceProps) {
  if (!traces.length) {
    return null;
  }

  return (
    <details className="tool-trace">
      <summary>
        <Wrench size={15} />

        {traces.length} MCP tool calls

        {latency !== undefined && (
          <span>
            {(latency / 1000).toFixed(2)}s
          </span>
        )}
      </summary>

      <div className="trace-list">
        {traces.map((trace, index) => (
          <div className="trace-item" key={index}>
            <div className="trace-heading">
              {trace.success ? (
                <CheckCircle2
                  size={17}
                  color="#16834a"
                />
              ) : (
                <XCircle
                  size={17}
                  color="#dc2626"
                />
              )}

              <strong>{trace.tool}</strong>

              <small>
                {trace.latency_ms.toFixed(0)} ms
              </small>
            </div>

            <pre>
              {JSON.stringify(
                trace.arguments,
                null,
                2
              )}
            </pre>
          </div>
        ))}
      </div>
    </details>
  );
}