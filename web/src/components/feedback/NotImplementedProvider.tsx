"use client";

import { createContext, useCallback, useContext, type ReactNode } from "react";
import { toast } from "sonner";

interface NotImplementedContextValue {
  showNotImplemented: () => void;
}

const NotImplementedContext = createContext<NotImplementedContextValue | null>(
  null,
);

export function NotImplementedProvider({ children }: { children: ReactNode }) {
  const showNotImplemented = useCallback(() => {
    toast.info("功能未开发，敬请期待", {
      duration: 2500,
    });
  }, []);

  return (
    <NotImplementedContext.Provider value={{ showNotImplemented }}>
      {children}
    </NotImplementedContext.Provider>
  );
}

export function useNotImplemented() {
  const context = useContext(NotImplementedContext);
  if (!context) {
    throw new Error("useNotImplemented must be used within NotImplementedProvider");
  }
  return context;
}
