import data from "./examples.json";

const gallery = import.meta.env.VITE_EXAMPLE_ORIGIN?.replace(/\/$/, "");
export const hasPhotos = Boolean(gallery || __LOCAL_PHOTOS__);
export default data.map(item => ({
  ...item,
  image: hasPhotos ? (gallery || "") + item.image : item.image.replace("/photo-", "/")
}));
