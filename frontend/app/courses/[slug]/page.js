import CourseDetailClient from "./course-detail-client";

export default async function CourseDetailPage({ params }) {
  const { slug } = await params;
  return <CourseDetailClient slug={slug} />;
}

