type SectionHeaderProps = {
  index: string;
  label: string;
  title: string;
  description: string;
  titleId: string;
};

export function SectionHeader({
  index,
  label,
  title,
  description,
  titleId,
}: SectionHeaderProps) {
  return (
    <div className="section-header">
      <p className="eyebrow">{`${index} · ${label}`}</p>
      <div className="section-heading-row">
        <h2 id={titleId}>{title}</h2>
        <p>{description}</p>
      </div>
    </div>
  );
}
