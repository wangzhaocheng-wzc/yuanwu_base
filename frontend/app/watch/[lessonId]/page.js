import WatchLessonClient from "./watch-lesson-client";

export default async function WatchLessonPage({ params }) {
  const { lessonId } = await params;
  return <WatchLessonClient lessonId={lessonId} />;
}
