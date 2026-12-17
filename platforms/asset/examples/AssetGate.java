import java.nio.file.Path;
import javax.xml.XMLConstants;
import javax.xml.parsers.DocumentBuilderFactory;

/** Read an ASSET JUnit report using only JDK 17+ libraries. */
public final class AssetGate {
    public static void main(String[] args) throws Exception {
        if (args.length != 1) throw new IllegalArgumentException("Expected a junit.xml path");
        var factory = DocumentBuilderFactory.newInstance();
        factory.setFeature(XMLConstants.FEATURE_SECURE_PROCESSING, true);
        factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);
        factory.setAttribute(XMLConstants.ACCESS_EXTERNAL_DTD, "");
        factory.setAttribute(XMLConstants.ACCESS_EXTERNAL_SCHEMA, "");
        var suite = factory.newDocumentBuilder().parse(Path.of(args[0]).toFile()).getDocumentElement();
        int count = suite.getElementsByTagName("testcase").getLength();
        if (!suite.getTagName().equals("testsuite") || !suite.getAttribute("name").equals("ASSET")
                || count == 0 || count != Integer.parseInt(suite.getAttribute("tests"))) {
            throw new IllegalArgumentException("Invalid or empty ASSET report");
        }
        for (String tag : new String[]{"failure", "error", "skipped"}) {
            String key = tag.equals("skipped") ? tag : tag + "s";
            if (!suite.getAttribute(key).equals("0") || suite.getElementsByTagName(tag).getLength() > 0) {
                System.err.println("ASSET gate failed for " + tag);
                System.exit(1);
            }
        }
        System.out.println("ASSET gate passed for " + count + " checks");
    }
}
