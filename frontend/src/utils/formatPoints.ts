export function formatPoints(value: number): string {
  const absoluteValue = Math.abs(value);
  const lastTwoDigits = absoluteValue % 100;
  const lastDigit = absoluteValue % 10;
  let unit = 'очков';

  if (lastTwoDigits < 11 || lastTwoDigits > 14) {
    if (lastDigit === 1) unit = 'очко';
    if (lastDigit >= 2 && lastDigit <= 4) unit = 'очка';
  }

  return `${value} ${unit}`;
}
