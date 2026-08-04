import LearningCourseClient from "./learning-course-client";

export default async function LearningCoursePage({ params }) {
  const { slug } = await params;
  return <LearningCourseClient slug={slug} />;
}
