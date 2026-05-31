"use client";

import { type ButtonHTMLAttributes, type ReactNode } from "react";
import { useNotImplemented } from "@/components/feedback/NotImplementedProvider";
import { cn } from "@/lib/utils";

interface NotImplementedButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: ReactNode;
}

export function NotImplementedButton({
  children,
  className,
  onClick,
  ...props
}: NotImplementedButtonProps) {
  const { showNotImplemented } = useNotImplemented();

  return (
    <button
      type="button"
      className={cn(className)}
      onClick={(event) => {
        onClick?.(event);
        showNotImplemented();
      }}
      {...props}
    >
      {children}
    </button>
  );
}

interface NotImplementedLinkProps {
  children: ReactNode;
  className?: string;
}

export function NotImplementedLink({
  children,
  className,
}: NotImplementedLinkProps) {
  const { showNotImplemented } = useNotImplemented();

  return (
    <button
      type="button"
      className={cn("cursor-pointer text-left", className)}
      onClick={showNotImplemented}
    >
      {children}
    </button>
  );
}
