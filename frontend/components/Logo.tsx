import Image from "next/image";

export function Logo({ size = 36 }: { size?: number }) {
  return (
    <Image
      src="/t-logo.jpg"
      alt="T Account"
      width={size}
      height={size}
      className="rounded-control"
    />
  );
}
