export function formatReadingTime(value: number): string {
  const absoluteValue = Math.abs(value);
  const lastTwoDigits = absoluteValue % 100;
  const lastDigit = absoluteValue % 10;
  let unit = 'минут';

  if (lastTwoDigits < 11 || lastTwoDigits > 14) {
    if (lastDigit === 1) unit = 'минута';
    if (lastDigit >= 2 && lastDigit <= 4) unit = 'минуты';
  }

  return `${value} ${unit}`;
}
