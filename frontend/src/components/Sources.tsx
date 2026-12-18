import type { Source } from "../types";

type Props = { sources: Source[] };

export default function Sources({ sources }: Props) {
  if (sources.length === 0) return null;

  return (
    <div>
      <h3>Sources: <span className="muted"> Please check source on Document </span></h3>
      {sources.map((source) => (
        <details key={source.page}>
          <summary>Page {source.page}</summary>
          <p className="page-text">{source.text}</p>
        </details>
      ))}
    </div>
  );
}