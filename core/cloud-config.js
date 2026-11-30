// The owner's free Firebase project (Realtime Database + Authentication), for the developer portal (admin.html):
// play log + gifts. These values are public by design (Firebase web config); the database rules in
// tools/firebase-rules.json decide who may read and write. Empty apiKey = the cloud features are off.
export const CLOUD = {
  apiKey: '',
  databaseURL: '',   // e.g. https://your-project-default-rtdb.firebaseio.com
};
