import { createBrowserRouter, Navigate } from "react-router-dom";
import { Layout } from "./Layout";
import { Home } from "../pages/Home";
import { SegmentBuckets } from "../pages/SegmentBuckets";
import { BucketWorkspace } from "../pages/BucketWorkspace";

export const router = createBrowserRouter([
  {
    element: <Layout />,
    children: [
      { path: "/", element: <Home /> },
      { path: "/s/:segmentId", element: <SegmentBuckets /> },
      { path: "/s/:segmentId/b/:bucketId", element: <BucketWorkspace /> },
      { path: "*", element: <Navigate to="/" replace /> },
    ],
  },
]);
