export const catalogEntryForTopic = (catalog, topicId) => catalog.find(item =>
  item.id === topicId || item.aliases?.includes(topicId));

export const topicIds = (catalog, topicId) => {
  const entry = catalogEntryForTopic(catalog, topicId);
  return entry ? [entry.id, ...(entry.aliases || [])] : [topicId];
};

export const activeMeetingTopics = (meeting, catalog) => meeting?.topics.filter(topic =>
  catalogEntryForTopic(catalog, topic.id)?.status !== 'completed') || [];

export const reorderActiveTopics = (topics, catalog, topicId, targetIndex) => {
  const active = topics.filter(topic => catalogEntryForTopic(catalog, topic.id)?.status !== 'completed');
  const sourceIndex = active.findIndex(topic => topic.id === topicId);
  if (sourceIndex < 0 || targetIndex < 0 || targetIndex >= active.length || sourceIndex === targetIndex) return topics;
  const reordered = [...active];
  reordered.splice(targetIndex, 0, reordered.splice(sourceIndex, 1)[0]);
  let index = 0;
  return topics.map(topic => catalogEntryForTopic(catalog, topic.id)?.status === 'completed' ? topic : reordered[index++]);
};

export const completedTopics = catalog => catalog.filter(topic => topic.status === 'completed');

export const hasPreparedReport = text => Boolean(text.trim()) && !/^[\s\-–—]+$/u.test(text);

export const canDownloadDraft = meeting => meeting?.status === 'draft' &&
  meeting.topics.some(topic => hasPreparedReport(topic.text));

export const topicReports = (meetings, ids, beforeDate = null) => meetings
  .filter(meeting => !beforeDate || meeting.date < beforeDate)
  .flatMap(meeting => meeting.topics
    .filter(topic => (Array.isArray(ids) ? ids.includes(topic.id) : topic.id === ids) && topic.text.trim())
    .map(topic => ({ date: meeting.date, text: topic.text })))
  .sort((a, b) => b.date.localeCompare(a.date));
