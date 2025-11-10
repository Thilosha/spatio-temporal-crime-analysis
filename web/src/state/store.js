import { createContext, useContext, useState } from 'react';

const Ctx = createContext(null);

export function Provider({ children }) {
const [filters, setFilters] = useState({ how: 0 });
return <Ctx.Provider value={{ filters, setFilters }}>{children}</Ctx.Provider>;
}

export function useStore() {
return useContext(Ctx);
}