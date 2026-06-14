import React from "react";
import { CodeBlock } from "./ui/CodeBlock";

function renderInline(text: string): React.ReactNode[] {
  const parts: React.ReactNode[] = [];
  // Matches: 
  // 1. [text](url) markdown link
  // 2. bare URLs starting with http://, https://, or www. (ignoring trailing punctuation)
  // 3. `inline code`
  // 4. **bold**
  // 5. *italic*
  const regex = /(\[([^\]]+)\]\(([^)]+)\))|(\b(?:https?:\/\/|www\.)[^\s,)>]+(?:\([^\s,)>]*\)|[^\s,;.:!?`'"()<>]))|(`[^`]+`)|(\*\*[^*]+\*\*)|(\*[^*]+\*)/g;
  let last = 0;
  let match: RegExpExecArray | null;

  while ((match = regex.exec(text)) !== null) {
    if (match.index > last) {
      parts.push(text.slice(last, match.index));
    }

    if (match[1]) {
      // [label](url)
      let href = match[3];
      if (href.startsWith("www.")) {
        href = `https://${href}`;
      }
      parts.push(
        <a
          key={parts.length}
          href={href}
          target="_blank"
          rel="noopener noreferrer"
          className="text-text-link hover:text-[#c7d2fe] transition-colors duration-150 underline break-all font-medium"
        >
          {renderInline(match[2])}
        </a>
      );
    } else if (match[4]) {
      // bare URL
      let href = match[4];
      if (href.startsWith("www.")) {
        href = `https://${href}`;
      }
      parts.push(
        <a
          key={parts.length}
          href={href}
          target="_blank"
          rel="noopener noreferrer"
          className="text-text-link hover:text-[#c7d2fe] transition-colors duration-150 underline break-all font-medium"
        >
          {match[4]}
        </a>
      );
    } else if (match[5]) {
      // `inline code`
      parts.push(
        <code key={parts.length} className="bg-bg-input text-[13px] px-1.5 py-[1px] rounded-[4px] font-mono text-text-primary border border-border-default">
          {match[5].slice(1, -1)}
        </code>
      );
    } else if (match[6]) {
      // **bold**
      parts.push(<strong key={parts.length} className="font-semibold">{renderInline(match[6].slice(2, -2))}</strong>);
    } else if (match[7]) {
      // *italic*
      parts.push(<em key={parts.length} className="italic">{renderInline(match[7].slice(1, -1))}</em>);
    }

    last = regex.lastIndex;
  }

  if (last < text.length) {
    parts.push(text.slice(last));
  }
  return parts;
}

export function MessageContent({ content }: { content: string }) {
  const codeBlockRegex = /```(\w*)\n?([\s\S]*?)```/g;
  const segments: React.ReactNode[] = [];
  let last = 0;
  let match: RegExpExecArray | null;

  while ((match = codeBlockRegex.exec(content)) !== null) {
    if (match.index > last) {
      const text = content.slice(last, match.index);
      segments.push(<TextBlock key={`t${segments.length}`} text={text} />);
    }
    const lang = match[1] || "";
    const code = match[2].replace(/\n$/, "");
    segments.push(
      <div key={`c${segments.length}`} className="my-3">
        <CodeBlock label={lang || undefined}>{code}</CodeBlock>
      </div>
    );
    last = codeBlockRegex.lastIndex;
  }

  if (last < content.length) {
    segments.push(<TextBlock key={`t${segments.length}`} text={content.slice(last)} />);
  }

  return <div className="space-y-2">{segments}</div>;
}

function TextBlock({ text }: { text: string }) {
  const lines = text.split("\n");
  const elements: React.ReactNode[] = [];
  let inList: "ul" | null = null;
  const listItems: React.ReactNode[] = [];

  const flushList = () => {
    if (inList && listItems.length > 0) {
      elements.push(
        <ul key={`ul${elements.length}`} className="list-disc list-inside space-y-1 text-[14px] text-text-primary">
          {listItems}
        </ul>
      );
      listItems.length = 0;
      inList = null;
    }
  };

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) {
      flushList();
      continue;
    }

    const bulletMatch = trimmed.match(/^[-*]\s+(.*)/);
    if (bulletMatch) {
      inList = "ul";
      listItems.push(<li key={`li${elements.length}-${i}`} className="leading-relaxed">{renderInline(bulletMatch[1])}</li>);
      continue;
    }

    const numMatch = trimmed.match(/^\d+[.)]\s+(.*)/);
    if (numMatch) {
      flushList();
      elements.push(
        <div key={`p${i}`} className="flex text-[14px] text-text-primary leading-relaxed">
          <span className="mr-2 text-text-muted shrink-0">{trimmed.match(/^\d+[.)]/)?.[0]}</span>
          <span>{renderInline(numMatch[1])}</span>
        </div>
      );
      continue;
    }

    flushList();
    if (trimmed.startsWith("### ")) {
      elements.push(<h3 key={`h3${i}`} className="text-[15px] font-semibold text-text-primary mt-1">{renderInline(trimmed.slice(4))}</h3>);
    } else if (trimmed.startsWith("## ")) {
      elements.push(<h2 key={`h2${i}`} className="text-[17px] font-semibold text-text-primary mt-2">{renderInline(trimmed.slice(3))}</h2>);
    } else if (trimmed.startsWith("# ")) {
      elements.push(<h1 key={`h1${i}`} className="text-[20px] font-semibold text-text-primary mt-2">{renderInline(trimmed.slice(2))}</h1>);
    } else {
      elements.push(<p key={`p${i}`} className="text-[14px] text-text-primary leading-relaxed">{renderInline(line)}</p>);
    }
  }

  flushList();
  return <>{elements}</>;
}
