from typing import Optional, Dict

class UrlReverser:
    def __init__(self):
        pass

    # Helper: check if four segments represent an IP host.
    def is_ip_host(self, seg1: str, seg2: str, seg3: str, seg4: str) -> bool:
        try:
            return all(0 <= int(seg) <= 65535 for seg in (seg1, seg2, seg3, seg4))
        except ValueError:
            return False

    # Reverse a URL string into its "reversed" format.
    def reverse_url(self, key: str) -> Optional[str]:
        if not key:
            return None
        pos = key.find("://")
        if pos == -1 or pos + 3 == len(key):
            return None
        num2 = pos + 3
        scheme = key[:pos]
        if scheme not in ("http", "https"):
            return None
        num3 = key.find('/', num2)
        if num3 == -1:
            num3 = len(key)
        if num3 == num2:
            return None
        text2 = key[num2:num3]
        parts = text2.split(':')
        text3 = None
        text4 = None
        if len(parts) == 2:
            text3, text4 = parts
            if len(text4) == 0 or len(text4) > 5:
                return None
        elif len(parts) == 1:
            text3 = parts[0]
        else:
            return None
        domain_parts = text3.split('.')
        if len(domain_parts) < 2:
            return None
        flag = False
        # a simple check: if the last part is numeric assume IP address.
        if domain_parts[-1].isdigit():
            if len(domain_parts) != 4 or not self.is_ip_host(*domain_parts):
                return None
            flag = True
        # Build the reversed string.
        res = []
        res.append("h" if scheme == "http" else "s")
        if text4 is not None:
            res.append(text4)
            # append '-' characters to pad to 5 characters total
            res.append('-' * (5 - len(text4)))
        else:
            res.append('-' * 5)
        if flag:
            res.append(text3)
            res.append('.')
        else:
            # reverse the order of domain parts and join with a dot
            for part in reversed(domain_parts):
                if not part:
                    return None
                res.append(part)
                res.append('.')
        if num3 != len(key):
            res.append(key[num3:])
        return "".join(res)

    # Extract a segmented reversed URL.
    # The parameter 'reversed' tells whether the input is already in the reversed format.
    def extract_segmented_reversed_url(self, input_url: str, reversed: bool = False, tlds: Optional[Dict] = None) -> Optional['SegmentedReversedUrl']:
        # For simplicity, tlds is assumed to be an empty dict if not provided.
        if tlds is None:
            tlds = {}
        reversed_key = input_url if reversed else self.reverse_url(input_url)
        if not reversed_key or len(reversed_key) < 6:
            return None
        if reversed_key[0] not in ('h', 's'):
            return None
        num = reversed_key.find('-')
        if num == -1 or num > 5:
            num = 6
        # (Optional) extract the port text if needed:
        text = reversed_key[1:num] if num > 1 else None

        num2 = 6
        if num2 >= len(reversed_key):
            return None
        num3 = reversed_key.find('/', num2)
        if num3 == -1:
            num3 = len(reversed_key)
        if num3 == num2:
            return None
        text2 = reversed_key[num2:num3]
        parts = [p for p in text2.split('.') if p]
        flag = (len(parts) == 4 and self.is_ip_host(*parts))
        i = num2
        if flag or len(parts) <= 2:
            i = num3
        else:
            flag2 = False
            while i < num3:
                if reversed_key[i] == '.':
                    key_sub = reversed_key[num2:i+1]
                    if key_sub in tlds:
                        flag2 = True
                    elif flag2:
                        i += 1
                        break
                i += 1
            if not flag2:
                # use first two parts lengths plus two dots
                i = num2 + len(parts[0]) + 1 + len(parts[1]) + 1

        # Determine the path suffix parts.
        if num3 == len(reversed_key):
            num4 = 0
            num5 = 0
            num6 = 0
        else:
            num5 = num3
            # Look for the next occurrence of '/' or '?' as a delimiter.
            pos_slash = reversed_key.find('/', num5+1)
            pos_qm = reversed_key.find('?', num5+1)
            candidates = [pos for pos in (pos_slash, pos_qm) if pos != -1]
            num4 = min(candidates) if candidates else num5
            num4 += 1

        reversed_domain = reversed_key[0:i]
        reversed_host_suffix = reversed_key[i:num3]
        l1_path_suffix = reversed_key[num5:num4]
        url_suffix = reversed_key[num4:len(reversed_key)]
        return SegmentedReversedUrl(reversed_domain, reversed_host_suffix, l1_path_suffix, url_suffix)


# Data class similar to SegmentedReversedUrl in C#
class SegmentedReversedUrl:
    def __init__(self, reversed_domain: str, reversed_host_suffix: str,
                 l1_path_suffix: str, url_suffix: str):
        self.reversed_domain = reversed_domain
        self.reversed_host_suffix = reversed_host_suffix
        self.l1_path_suffix = l1_path_suffix
        self.url_suffix = url_suffix

    def __repr__(self):
        return (f"SegmentedReversedUrl(reversed_domain={self.reversed_domain!r}, "
                f"reversed_host_suffix={self.reversed_host_suffix!r}, "
                f"l1_path_suffix={self.l1_path_suffix!r}, "
                f"url_suffix={self.url_suffix!r})")


# A simplified URLFeatures "calculator."
def get_url_features(reversed_host_suffix: str, reversed_domain: str, l1_path_suffix: str, url_suffix: str) -> dict:
    features = {}
    # For illustration, compute a few features:
    features["host_depth"] = reversed_host_suffix.count('.')
    features["path_depth"] = (l1_path_suffix + url_suffix).count('/')
    features["num_query_params"] = (url_suffix.count('?'))  # simplified
    features["url_length"] = len(reversed_domain) + len(reversed_host_suffix) + len(l1_path_suffix) + len(url_suffix)
    features["is_default_protocol"] = reversed_domain[0] in ('h', 's')
    # (Additional features could be added here as needed.)
    return features


class URLFeatures:
    @classmethod
    def from_segmented_rurl(cls, segmented: SegmentedReversedUrl) -> dict:
        return get_url_features(segmented.reversed_host_suffix,
                               segmented.reversed_domain,
                               segmented.l1_path_suffix,
                               segmented.url_suffix)
