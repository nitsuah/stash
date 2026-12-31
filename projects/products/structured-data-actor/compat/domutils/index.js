// domutils 4.1.2 is the first release with the denial-of-service fixes, but cheerio 1.2.0,
// cheerio-select and css-select still import the helpers below from it (#607).
export * from 'domutils4';
export { hasChildren, isCDATA, isComment, isDocument, isTag, isText } from 'domhandler';

export function findOneChild(test, nodes) {
    return nodes.find(test);
}
