import { Link } from "react-router";

export default function NotFoundPage() {
  return (
    <div className="flex min-h-full flex-col items-center justify-center gap-3 p-6 text-center">
      <h1 className="text-lg font-bold">Page not found</h1>
      <p className="text-sm text-muted">This page does not exist.</p>
      <Link to="/" className="text-sm text-brand underline">
        Go to the order page
      </Link>
    </div>
  );
}
