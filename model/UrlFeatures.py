import re
from enum import IntEnum


class Fields(IntEnum):
    HostDepth = 0
    PathDepth = 1
    NumQueryParams = 2
    NumGenericSegs = 3
    UrlLength = 4
    HostLength = 5
    IsDefaultPort = 6
    IsDefaultProtocol = 7
    IsDomainHomePage = 8
    IsIPHost = 9
    IsHostHomePage = 10
    IsHttps = 11


class URLFeatures:
    # Static constants and arrays
    NumFields = len(Fields)
    queryParamIdentifier = '?'
    queryParamDelimeters = list("&;")
    genericSegmentDelims = list("`~!@#$^&*()-_=+;:'\"/?|\\[]{},.")
    # These two tables are built from the above delimeters.
    genericSegmentDelimsOptArray = None  # will be computed below
    revseredGenericSegmentTable = None     # will be computed below

    def __init__(self):
        # Initialize a list of unsigned shorts (we simply use ints in Python)
        self.data = [0] * URLFeatures.NumFields
        self.reversedDomain = ""
        self.reversedHostSuffix = ""

    # -------------------- Properties --------------------
    @property
    def ReversedDomain(self):
        return self.reversedDomain

    @property
    def ReversedHostSuffix(self):
        return self.reversedHostSuffix

    @property
    def HostDepth(self):
        return self.data[Fields.HostDepth]

    @HostDepth.setter
    def HostDepth(self, value):
        self.data[Fields.HostDepth] = value

    @property
    def PathDepth(self):
        return self.data[Fields.PathDepth]

    @PathDepth.setter
    def PathDepth(self, value):
        self.data[Fields.PathDepth] = value

    @property
    def NumQueryParams(self):
        return self.data[Fields.NumQueryParams]

    @NumQueryParams.setter
    def NumQueryParams(self, value):
        self.data[Fields.NumQueryParams] = value

    @property
    def NumGenericSegs(self):
        return self.data[Fields.NumGenericSegs]

    @NumGenericSegs.setter
    def NumGenericSegs(self, value):
        self.data[Fields.NumGenericSegs] = value

    @property
    def UrlLength(self):
        return self.data[Fields.UrlLength]

    @UrlLength.setter
    def UrlLength(self, value):
        self.data[Fields.UrlLength] = value

    @property
    def HostLength(self):
        return self.data[Fields.HostLength]

    @HostLength.setter
    def HostLength(self, value):
        self.data[Fields.HostLength] = value

    @property
    def IsDefaultPort(self):
        return self.data[Fields.IsDefaultPort] == 1

    @IsDefaultPort.setter
    def IsDefaultPort(self, value):
        self.data[Fields.IsDefaultPort] = 1 if value else 0

    @property
    def IsDefaultProtocol(self):
        return self.data[Fields.IsDefaultProtocol] == 1

    @IsDefaultProtocol.setter
    def IsDefaultProtocol(self, value):
        self.data[Fields.IsDefaultProtocol] = 1 if value else 0

    @property
    def IsDomainHomePage(self):
        return (self.IsDefaultPort and self.IsDefaultProtocol and
                self.HostDepth == 0 and self.PathDepth == 0 and
                self.NumQueryParams == 0)

    @property
    def IsIPHost(self):
        return self.data[Fields.IsIPHost] == 1

    @IsIPHost.setter
    def IsIPHost(self, value):
        self.data[Fields.IsIPHost] = 1 if value else 0

    @property
    def IsHostHomePage(self):
        return self.IsDefaultPort and self.IsDefaultProtocol and self.PathDepth == 0 and self.NumQueryParams == 0

    @property
    def IsHttps(self):
        return self.data[Fields.IsHttps] == 1

    @IsHttps.setter
    def IsHttps(self, value):
        self.data[Fields.IsHttps] = 1 if value else 0

    # -------------------- Instance Methods --------------------
    def to_array(self):
        self.data[Fields.IsDomainHomePage] = 1 if self.IsDomainHomePage else 0
        self.data[Fields.IsHostHomePage] = 1 if self.IsHostHomePage else 0
        return self.data

    def __str__(self):
        return " ".join(str(x) for x in self.to_array())

    def __eq__(self, other):
        if not isinstance(other, URLFeatures):
            return False
        return self.to_array() == other.to_array()

    def __hash__(self):
        return hash(tuple(self.data))

    # -------------------- Static Helper Methods --------------------
    @staticmethod
    def generate_delims_array(a):
        arr = [False] * 65536
        for c in a:
            arr[ord(c)] = True
        return arr

    @staticmethod
    def from_reversed_url(reversedUrl: str, domain: str, host: str):
        """
        Create URLFeatures from a reversed URL given the original domain and host.
        """
        feat = URLFeatures()
        if len(host) < len(domain):
            raise Exception("Host length is shorter than domain length.")

        # Determine host depth by examining the part after the domain.
        text = host[len(domain):]
        parts = [p for p in text.split('.') if p]
        if parts and (parts[0] != "www" or len(parts) > 1):
            feat.HostDepth = len(parts)

        # Check whether the host (minus the first 6 characters) appears to be an IP address.
        text2 = host[6:]
        parts = [p for p in text2.split('.') if p]
        # (Assumes a function UrlReverser.is_ip_host exists; see the separate conversion of UrlReverser.)
        from UrlReverser import is_ip_host  # or define your own version
        feat.IsIPHost = (len(parts) == 4 and is_ip_host(parts[0], parts[1], parts[2], parts[3]))

        if len(reversedUrl) < len(host):
            raise Exception("Reversed URL shorter than host length")

        text3 = reversedUrl[len(host):]
        parts = [p for p in text3.split('/') if p]
        feat.PathDepth = len(parts)
        idx = text3.find('?')
        if idx >= 0:
            text4 = text3[idx + 1:]
            # Split on query param delimeters (using regex)
            parts = re.split(r'[&;]', text4)
            feat.NumQueryParams = len(parts)

        text5 = reversedUrl[6:]
        if text5.endswith("/"):
            text5 = text5[:-1]
        # Split by any of the generic segment delimiters (using a regex character class)
        parts = re.split("[" + re.escape("".join(URLFeatures.genericSegmentDelims)) + "]", text5)
        feat.NumGenericSegs = len(parts) - 1

        feat.UrlLength = len(reversedUrl) - 6 - 1
        feat.HostLength = len(host) - 6 - 1
        feat.IsDefaultProtocol = (reversedUrl[0] in ('h', 's'))
        feat.IsDefaultPort = all(reversedUrl[i] == '-' for i in range(1, 6))
        return feat

    @staticmethod
    def get_host_depth(reversedHostSuffix: str) -> int:
        if reversedHostSuffix == "www.":
            return 0
        return reversedHostSuffix.count('.')

    @staticmethod
    def is_ip_host_reversed(reversedDomain: str, reversedHostSuffix: str) -> bool:
        num = 0
        flag = True
        flag2 = True
        for ch in reversedDomain[6:]:
            if ch == '.':
                num += 1
                flag = flag and (not flag2)
                flag2 = True
            else:
                flag2 = False
                if ch < '0' or ch > '9':
                    flag = False
        return num == 4 and flag and (len(reversedHostSuffix) == 0)

    @staticmethod
    def get_host_length(reversedDomain: str, reversedHostSuffix: str) -> int:
        return len(reversedDomain) + len(reversedHostSuffix) - 6 - 1

    @staticmethod
    def get_url_length(urlSuffix: str, l1PathSuffix: str, hostLength: int) -> int:
        return len(urlSuffix) + len(l1PathSuffix) + hostLength

    @staticmethod
    def get_is_default_port(reversedDomain: str) -> bool:
        return all(reversedDomain[i] == '-' for i in range(1, 6))

    @staticmethod
    def get_is_default_protocol(reversedDomain: str) -> bool:
        return reversedDomain[0] in ('h', 's')

    @staticmethod
    def get_is_https(reversedDomain: str) -> bool:
        return reversedDomain[0] == 's'

    @staticmethod
    def get_number_of_generic_segments(reversedDomain: str, reversedHostSuffix: str,
                                       l1PathSuffix: str, urlSuffix: str) -> int:
        text = reversedDomain[6:] + reversedHostSuffix + l1PathSuffix + urlSuffix
        if text.endswith('/'):
            text = text[:-1]
        num = 0
        for ch in text:
            if URLFeatures.genericSegmentDelimsOptArray[ord(ch)]:
                num += 1
        return num


    @staticmethod
    def get_number_of_generic_segments_v2(reversedDomain: str, reversedHostSuffix: str,
                                       l1PathSuffix: str, urlSuffix: str) -> int:
        text = reversedDomain[6:] + reversedHostSuffix + l1PathSuffix + urlSuffix
        if text.endswith('/'):
            text = text[:-1]
            
        return sum(c in genericSegmentDelimsSet for c in text)


    @staticmethod
    def get_path_depth_query_params(l1PathSuffix: str, urlSuffix: str):
        flag = True
        flag2 = False
        flag3 = False
        pathDepth = 0
        numQueryParams = 0
        if len(l1PathSuffix) > 0 and l1PathSuffix[-1] == '?':
            flag2 = True
            flag3 = True
        if len(l1PathSuffix) > 2 and not flag3:
            pathDepth += 1
        for ch in urlSuffix:
            if ch == '/':
                if not flag:
                    pathDepth += 1
                flag = True
            else:
                flag = False
            if ch == '?':
                flag2 = True
            else:
                if flag2 and (ch in URLFeatures.queryParamDelimeters):
                    numQueryParams += 1
        if flag2:
            numQueryParams += 1
        if (len(urlSuffix) > 0 and not flag) or (len(l1PathSuffix) > 1 and pathDepth == 0):
            pathDepth += 1
        return pathDepth, numQueryParams

    @staticmethod
    def get_url_features_v2(reversedHostSuffix: str, reversedDomain: str,
                         l1PathSuffix: str, urlSuffix: str):
        feat = URLFeatures()
        feat.HostDepth = URLFeatures.get_host_depth(reversedHostSuffix)
        feat.IsIPHost = URLFeatures.is_ip_host_reversed(reversedDomain, reversedHostSuffix)
        pathDepth, numQueryParams = URLFeatures.get_path_depth_query_params(l1PathSuffix, urlSuffix)
        feat.PathDepth = pathDepth
        feat.NumQueryParams = numQueryParams
        feat.NumGenericSegs = URLFeatures.get_number_of_generic_segments_v2(reversedDomain,
                                                                         reversedHostSuffix,
                                                                         l1PathSuffix,
                                                                         urlSuffix)
        feat.HostLength = URLFeatures.get_host_length(reversedDomain, reversedHostSuffix)
        feat.UrlLength = URLFeatures.get_url_length(urlSuffix, l1PathSuffix, feat.HostLength)
        feat.IsDefaultProtocol = URLFeatures.get_is_default_protocol(reversedDomain)
        feat.IsDefaultPort = URLFeatures.get_is_default_port(reversedDomain)
        feat.IsHttps = URLFeatures.get_is_https(reversedDomain)
        feat.reversedDomain = reversedDomain
        feat.reversedHostSuffix = reversedHostSuffix
        return feat

    def get_url_features(reversedHostSuffix: str, reversedDomain: str,
                         l1PathSuffix: str, urlSuffix: str):
        feat = URLFeatures()
        feat.HostDepth = URLFeatures.get_host_depth(reversedHostSuffix)
        feat.IsIPHost = URLFeatures.is_ip_host_reversed(reversedDomain, reversedHostSuffix)
        pathDepth, numQueryParams = URLFeatures.get_path_depth_query_params(l1PathSuffix, urlSuffix)
        feat.PathDepth = pathDepth
        feat.NumQueryParams = numQueryParams
        feat.NumGenericSegs = URLFeatures.get_number_of_generic_segments(reversedDomain,
                                                                         reversedHostSuffix,
                                                                         l1PathSuffix,
                                                                         urlSuffix)
        feat.HostLength = URLFeatures.get_host_length(reversedDomain, reversedHostSuffix)
        feat.UrlLength = URLFeatures.get_url_length(urlSuffix, l1PathSuffix, feat.HostLength)
        feat.IsDefaultProtocol = URLFeatures.get_is_default_protocol(reversedDomain)
        feat.IsDefaultPort = URLFeatures.get_is_default_port(reversedDomain)
        feat.IsHttps = URLFeatures.get_is_https(reversedDomain)
        feat.reversedDomain = reversedDomain
        feat.reversedHostSuffix = reversedHostSuffix
        return feat

    @staticmethod
    def from_segmented_rurl(url):
        """
        Create a URLFeatures instance from a SegmentedReversedUrl object and store intermediate results.
        Assumes that the passed 'url' has properties:
          ReversedDomain, ReversedHostSuffix, L1PathSuffix, and UrlSuffix.
        """
        #intermediateResults["ReversedHostSuffix"] = str(url.ReversedHostSuffix)
        #intermediateResults["ReversedDomain"] = str(url.ReversedDomain)
        #intermediateResults["L1PathSuffix"] = str(url.L1PathSuffix)
        #intermediateResults["UrlSuffix"] = str(url.UrlSuffix)
        return URLFeatures.get_url_features(url.ReversedHostSuffix, url.ReversedDomain,
                                            url.L1PathSuffix, url.UrlSuffix)

    @staticmethod
    def from_segmented_rurl_v1(url):
        """
        Alternate version based on the segmented reversed URL.
        """
        feat = URLFeatures()
        if url.ReversedHostSuffix != "www.":
            feat.HostDepth = url.ReversedHostSuffix.count('.')
        num2 = 0
        flag = True
        flag2 = True
        for ch in url.ReversedDomain[6:]:
            if ch == '.':
                num2 += 1
                flag = flag and (not flag2)
                flag2 = True
            else:
                flag2 = False
                if ch < '0' or ch > '9':
                    flag = False
        feat.IsIPHost = (num2 == 4 and flag and len(url.ReversedHostSuffix) == 0)
        flag3 = True
        flag4 = False
        flag5 = False
        if len(url.L1PathSuffix) > 0 and url.L1PathSuffix[-1] == '?':
            flag4 = True
            flag5 = True
        if len(url.L1PathSuffix) > 2 and not flag5:
            feat.PathDepth += 1
        flag_temp = True
        for ch in url.UrlSuffix:
            if ch == '/':
                if not flag_temp:
                    feat.PathDepth += 1
                flag_temp = True
            else:
                flag_temp = False
            if ch == '?':
                flag4 = True
            else:
                if flag4 and (ch in URLFeatures.queryParamDelimeters):
                    feat.NumQueryParams += 1
        if flag4:
            feat.NumQueryParams += 1
        if (len(url.UrlSuffix) > 0 and not flag_temp) or (len(url.L1PathSuffix) > 1 and feat.PathDepth == 0):
            feat.PathDepth += 1
        text = url.ReversedDomain[6:] + url.ReversedHostSuffix + url.L1PathSuffix + url.UrlSuffix
        if text.endswith('/'):
            text = text[:-1]
        num_generic = 0
        for ch in text:
            if URLFeatures.genericSegmentDelimsOptArray[ord(ch)]:
                num_generic += 1
        feat.NumGenericSegs = num_generic
        feat.HostLength = len(url.ReversedDomain) + len(url.ReversedHostSuffix) - 6 - 1
        feat.UrlLength = len(url.UrlSuffix) + len(url.L1PathSuffix) + feat.HostLength
        feat.IsDefaultProtocol = url.ReversedDomain[0] in ('h', 's')
        feat.IsDefaultPort = all(url.ReversedDomain[i] == '-' for i in range(1, 6))
        return feat

    @staticmethod
    def from_blw_shreded_keys_v2(reversedDomain: str, reversedSubDomain: str,
                                 l1Path: str, l2Path: str, restOfUrl: str):
        if any(x is None for x in [reversedDomain, reversedSubDomain, l1Path, l2Path, restOfUrl]):
            msg = (f"Cannot process null entries for URLFeatures - "
                   f"reversedDomain: {reversedDomain}; reversedSubDomain: {reversedSubDomain}; "
                   f"l1Path: {l1Path}; l2Path: {l2Path}; restOfUrl: {restOfUrl};")
            raise Exception(msg)
        feat = URLFeatures()
        feat.NumGenericSegs = 1
        feat.IsIPHost = True
        flag = True
        num = 0
        for ch in reversedDomain:
            if ch == '.':
                if not flag:
                    flag = True
            elif ch in '0123456789':
                if flag:
                    num += 1
                    flag = False
            else:
                feat.IsIPHost = False
                if flag:
                    num += 1
                    flag = False
            if URLFeatures.is_generic_segment_delims(ch):
                feat.NumGenericSegs += 1
        if num != 2:
            feat.IsIPHost = False

        flag2 = True
        flag3 = True
        num3 = 0
        if len(reversedSubDomain) > 0:
            feat.NumGenericSegs += 1
        for ch in reversedSubDomain:
            if ch == '.':
                if not flag2:
                    flag2 = True
                flag3 = False
            elif ch == 'w':
                if flag3 and len(reversedSubDomain) >= 3:
                    flag3 = False
                if flag2:
                    num3 += 1
                    flag2 = False
                feat.IsIPHost = False
            elif ch in '0123456789':
                if flag2:
                    num3 += 1
                    flag2 = False
                flag3 = False
            else:
                feat.IsIPHost = False
                if flag2:
                    num3 += 1
                    flag2 = False
            if URLFeatures.is_generic_segment_delims(ch):
                feat.NumGenericSegs += 1
        if num3 != 2:
            feat.IsIPHost = False
        if feat.IsIPHost:
            feat.HostDepth = 0
        elif num3 > 1 or not flag3:
            feat.HostDepth = num3

        indexOfScheme, isDefaultProtocol, isDefaultPort = URLFeatures.get_index_of_scheme_section_in_rest_of_url(
            restOfUrl, out_isDefaultProtocol=True, out_isDefaultPort=True)
        feat.IsDefaultProtocol = isDefaultProtocol
        feat.IsDefaultPort = isDefaultPort

        flag4 = True
        if l1Path:
            feat.PathDepth += 1
            feat.NumGenericSegs += 1
            for ch in l1Path:
                if URLFeatures.is_generic_segment_delims(ch):
                    feat.NumGenericSegs += 1
            if l2Path:
                feat.PathDepth += 1
                feat.NumGenericSegs += 1
                for ch in l2Path:
                    if URLFeatures.is_generic_segment_delims(ch):
                        feat.NumGenericSegs += 1

        for m in range(indexOfScheme):
            c = restOfUrl[m]
            if c != '/':
                if c == '?' and feat.NumQueryParams == 0:
                    feat.NumQueryParams = URLFeatures.count_via_scan(restOfUrl, m) + 1
                if flag4:
                    flag4 = False
                    feat.PathDepth += 1
            else:
                if not flag4:
                    flag4 = True
            if URLFeatures.is_generic_segment_delims(c) and (m < indexOfScheme - 1 or restOfUrl[m] != '/'):
                feat.NumGenericSegs += 1

        feat.HostLength = URLFeatures.get_sub_domain_length(reversedSubDomain) + len(reversedDomain)
        feat.UrlLength = (feat.HostLength +
                          URLFeatures.get_l1_path_length(l1Path) +
                          URLFeatures.get_2_path_length(l2Path) +
                          indexOfScheme)
        return feat

    @staticmethod
    def from_blw_shreded_keys(reversedDomain: str, reversedSubDomain: str,
                              l1Path: str, l2Path: str, restOfUrl: str):
        if any(x is None for x in [reversedDomain, reversedSubDomain, l1Path, l2Path, restOfUrl]):
            msg = (f"Cannot process null entries for URLFeatures - "
                   f"reversedDomain: {reversedDomain}; reversedSubDomain: {reversedSubDomain}; "
                   f"l1Path: {l1Path}; l2Path: {l2Path}; restOfUrl: {restOfUrl};")
            raise Exception(msg)
        indexOfScheme = URLFeatures.get_index_of_scheme_section_in_rest_of_url_simple(restOfUrl)
        text = restOfUrl[indexOfScheme:]
        text2 = restOfUrl[:indexOfScheme] if indexOfScheme > 0 else ""
        feat = URLFeatures()
        parts = [p for p in reversedSubDomain.split('.') if p]
        if parts and (parts[0] != "www" or len(parts) > 1):
            feat.HostDepth = len(parts)
        # Build the combined path string.
        text3 = "/" if (l2Path or (not text2.startswith("/"))) else ""
        text4 = l1Path + text3 + l2Path + text2
        parts = [p for p in text4.split('/') if p]
        feat.PathDepth = len(parts)
        idx = text4.find('?')
        if idx >= 0:
            input_part = text4[idx + 1:]
            feat.NumQueryParams = URLFeatures.count_via_scan(input_part) + 1
        text5 = ((reversedSubDomain + ".") if reversedSubDomain else "") + \
                (reversedDomain if reversedDomain else "") + \
                (text4 if text4.startswith("/") else "/" + text4)
        if text5.endswith("/"):
            text5 = text5[:-1]
        parts = re.split("[" + re.escape("".join(URLFeatures.genericSegmentDelims)) + "]", text5)
        feat.NumGenericSegs = len(parts)
        feat.HostLength = URLFeatures.get_sub_domain_length(reversedSubDomain) + len(reversedDomain)
        feat.UrlLength = feat.HostLength + URLFeatures.get_l1_path_length(l1Path) + URLFeatures.get_2_path_length(l2Path) + len(text2)
        feat.IsDefaultPort = text.startswith("//")
        lower_text = text.lower()
        feat.IsDefaultProtocol = ("/http/" in lower_text or "/https/" in lower_text)
        sub_parts = [p for p in reversedDomain.split('.') if p]
        feat.IsIPHost = (len(parts) == 2 and len(sub_parts) == 2 and
                         # (Assumes UrlReverser.is_ip_host is available)
                         __import__("UrlReverser").is_ip_host(parts[0], parts[1], sub_parts[0], sub_parts[1]))
        return feat

    @staticmethod
    def get_index_of_scheme_section_in_rest_of_url(restOfUrl: str, out_isDefaultProtocol=False, out_isDefaultPort=False):
        """
        Returns a tuple: (index, isDefaultProtocol, isDefaultPort)
        """
        isDefaultProtocol = True
        isDefaultPort = True
        if len(restOfUrl) < 4:
            return 0, isDefaultProtocol, isDefaultPort
        num = 0
        flag = True
        flag2 = True
        num2 = len("http")
        num3 = len("https")
        num4 = len(restOfUrl) - 1
        for num5 in range(len(restOfUrl) - 1, -1, -1):
            c = restOfUrl[num5]
            if c == '/':
                num += 1
                if num == 4:
                    if num5 + 1 != num4:
                        isDefaultPort = False
                    return num5, isDefaultProtocol, isDefaultPort
                elif num == 3:
                    if num2 != 0 and num3 != 0:
                        isDefaultProtocol = False
                    num4 = num5
            elif num == 2:
                num2 -= 1
                num3 -= 1
                if isDefaultProtocol:
                    if num2 < 0 and num3 < 0:
                        isDefaultProtocol = False
                    flag3 = False
                    flag4 = False
                    if num2 >= 0 and "http"[num2] == restOfUrl[num5] and flag:
                        flag3 = True
                    if num3 >= 0 and "https"[num3] == restOfUrl[num5] and flag2:
                        flag4 = True
                    if not (flag3 or flag4):
                        isDefaultProtocol = False
                    flag = flag3
                    flag2 = flag4
        return 0, isDefaultProtocol, isDefaultPort

    @staticmethod
    def get_index_of_scheme_section_in_rest_of_url_simple(restOfUrl: str) -> int:
        if len(restOfUrl) < 4:
            return 0
        num = 0
        for i in range(len(restOfUrl) - 1, -1, -1):
            if restOfUrl[i] == '/':
                num += 1
                if num == 4:
                    return i
        return 0

    @staticmethod
    def get_sub_domain_length(subDomain: str) -> int:
        return URLFeatures.get_incremented_length(subDomain)

    @staticmethod
    def get_l1_path_length(l1Path: str) -> int:
        return URLFeatures.get_incremented_length(l1Path)

    @staticmethod
    def get_2_path_length(l2Path: str) -> int:
        return URLFeatures.get_incremented_length(l2Path)

    @staticmethod
    def get_incremented_length(keyPart: str) -> int:
        return len(keyPart) + 1 if keyPart else 0

    @staticmethod
    def count_via_scan(input_str: str, start: int = 0) -> int:
        count = 0
        for ch in input_str[start:]:
            if ch in ('&', ';'):
                count += 1
        return count

    @staticmethod
    def is_generic_segment_delims(c: str) -> bool:
        return URLFeatures.revseredGenericSegmentTable[ord(c)]


# ----- Static initializer (run once) -----
URLFeatures.NumFields = len(Fields)
URLFeatures.queryParamDelimeters = list("&;")
URLFeatures.genericSegmentDelims = list("`~!@#$^&*()-_=+;:'\"/?|\\[]{},.")
URLFeatures.genericSegmentDelimsOptArray = URLFeatures.generate_delims_array(URLFeatures.genericSegmentDelims)
URLFeatures.revseredGenericSegmentTable = [False] * 65536
for ch in URLFeatures.genericSegmentDelims:
    URLFeatures.revseredGenericSegmentTable[ord(ch)] = True

genericSegmentDelimsSet = set(URLFeatures.genericSegmentDelims)
