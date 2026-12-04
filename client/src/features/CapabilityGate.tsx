import type { ReactNode } from "react";
import type { Capabilities } from "../api/system";

type CapabilityGateProps = {
  capabilities: Capabilities | null;
  required: string;
  children: ReactNode;
  pending?: ReactNode;
  unavailable?: ReactNode;
};

export default function CapabilityGate({
  capabilities,
  required,
  children,
  pending,
  unavailable,
}: CapabilityGateProps) {
  if (capabilities === null) {
    return <>{pending}</>;
  }
  return <>{capabilities[required] === true ? children : unavailable}</>;
}
