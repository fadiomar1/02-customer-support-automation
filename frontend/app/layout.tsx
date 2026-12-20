import type {Metadata} from "next";
import "./globals.css";
export const metadata:Metadata={title:"SupportFlow AI",description:"Customer support and sales automation"};
export default function Layout({children}:{children:React.ReactNode}){return <html lang="en" dir="ltr"><body>{children}</body></html>}
