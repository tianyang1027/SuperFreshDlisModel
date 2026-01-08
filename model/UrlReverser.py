import os
import re

class SegmentedReversedUrl:
    def __init__(self, reversed_domain, reversed_host_suffix, l1_path_suffix, url_suffix):
        self._reversed_domain = reversed_domain
        self._reversed_host_suffix = reversed_host_suffix
        self._l1_path_suffix = l1_path_suffix
        self._url_suffix = url_suffix

    @property
    def ReversedDomain(self):
        return self._reversed_domain

    @property
    def Domain(self):
        return self._reversed_domain

    @property
    def ReversedHostSuffix(self):
        return self._reversed_host_suffix

    @ReversedHostSuffix.setter
    def ReversedHostSuffix(self, value):
        self._reversed_host_suffix = value

    @property
    def HostSuffix(self):
        return self._reversed_host_suffix

    @HostSuffix.setter
    def HostSuffix(self, value):
        self._reversed_host_suffix = value

    @property
    def L1PathSuffix(self):
        return self._l1_path_suffix

    @L1PathSuffix.setter
    def L1PathSuffix(self, value):
        self._l1_path_suffix = value

    @property
    def UrlSuffix(self):
        return self._url_suffix

    @UrlSuffix.setter
    def UrlSuffix(self, value):
        self._url_suffix = value

    @property
    def ReversedHost(self):
        return self.ReversedDomain + self._reversed_host_suffix

    @property
    def ReversedL1Path(self):
        return self.ReversedHost + self._l1_path_suffix

    @property
    def ReversedUrl(self):
        return self._reversed_domain + self._reversed_host_suffix + self._l1_path_suffix + self._url_suffix


class UrlReverser:
    # Constants
    tld_file_param_name = "tldfile"
    scheme_http = "http"
    scheme_https = "https"
    scheme_suffix = "://"
    port_delimiter = ':'
    host_delimiter = '.'
    path_delimiter = '/'
    l1_path_delimiters = ['/', '?']
    max_port_length = 5
    scheme_http_encoding_symbol = 'h'
    scheme_https_encoding_symbol = 's'
    port_spacer = '-'
    protocol_prefix_length = 6

    def __init__(self, tldfn=None):
        self.tlds = {}
        self.reversed_tlds = {}
        self.max_tld_segs = 0
        if tldfn is not None:
            self._load_tlds(tldfn)

    def initialize(self, parameters: dict):
        if parameters is None:
            raise Exception("Parameters dictionary is not specified")
        if self.tld_file_param_name not in parameters:
            raise Exception("tldfilename parameter not found")
        # Use only the file name (basename) similar to Path.GetFileName
        self._load_tlds(os.path.basename(parameters[self.tld_file_param_name]))

    def _load_tlds(self, tldfn: str):
        self.tlds.clear()
        self.reversed_tlds.clear()
        with open(tldfn, "r", encoding="utf-8") as file:
            for line in file:
                text = line.strip()
                if len(text) != 0:
                    # Split on '.' ignoring empty entries.
                    parts = [p for p in text.split('.') if p]
                    # The original code expected at most 3 parts.
                    text2 = ""
                    text3 = ""
                    for num in range(len(parts) - 1, -1, -1):
                        text2 += parts[num] + "."
                        text3 += parts[len(parts) - 1 - num] + "."
                    key = text2.lower()
                    self.tlds[key] = False
                    key2 = text3.lower()
                    self.reversed_tlds[key2] = False
                    self.max_tld_segs = max(self.max_tld_segs, len(parts))

    @staticmethod
    def reverse(key: str) -> str:
        if not key:
            return None
        idx = key.find("://")
        if idx == -1 or idx + 3 == len(key):
            return None
        num2 = idx + 3
        scheme = key[:idx]
        if scheme != "http" and scheme != "https":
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
            text3 = parts[0]
            text4 = parts[1]
            if len(text4) == 0 or len(text4) > 5:
                return None
        elif len(parts) == 1:
            text3 = parts[0]
        else:
            return None

        array2 = text3.split('.')
        if len(array2) < 2:
            return None

        flag = False
        # Check if the last segment is numeric (attempting to parse as ushort)
        try:
            _ = int(array2[-1])
            # For an IP host the number of segments must be exactly 4 and all must be valid.
            if len(array2) != 4 or not UrlReverser.is_ip_host(array2[0], array2[1], array2[2], array2[3]):
                return None
            flag = True
        except ValueError:
            pass

        sb = []
        if scheme == "http":
            sb.append('h')
        else:
            sb.append('s')

        if text4 is not None:
            sb.append(text4)
            sb.append(UrlReverser.port_spacer * (5 - len(text4)))
        else:
            sb.append(UrlReverser.port_spacer * 5)

        if flag:
            sb.append(text3)
            sb.append('.')
        else:
            # Append the domain parts in reverse order with a dot after each.
            for seg in reversed(array2):
                if len(seg) == 0:
                    return None
                sb.append(seg)
                sb.append('.')

        if num3 != len(key):
            sb.append(key[num3:])
        return "".join(sb)

    @staticmethod
    def reverse_back_parts(domain: str, host_suffix: str, l1_path: str, url_suffix: str) -> str:
        if domain is None or host_suffix is None or l1_path is None or url_suffix is None:
            return None
        return UrlReverser.reverse_back(domain + host_suffix + l1_path + url_suffix)

    @staticmethod
    def reverse_back(reversed_key: str) -> str:
        if not reversed_key:
            return None
        if len(reversed_key) < 6:
            return None

        if reversed_key[0] == 'h':
            scheme = "http"
        elif reversed_key[0] == 's':
            scheme = "https"
        else:
            return None

        num = reversed_key.find('-')
        if num == -1 or num > 5:
            num = 6

        port = None
        if num > 1:
            port = reversed_key[1:num]

        num2 = 6
        if num2 >= len(reversed_key):
            return None

        num3 = reversed_key.find('/', num2)
        if num3 == -1:
            num3 = len(reversed_key)
        if num3 == num2:
            return None

        # Remove the trailing dot from the domain part (mimicking Substring with length num3-num2-1)
        if num3 - num2 - 1 <= 0:
            return None
        text3 = reversed_key[num2:num3 - 1]
        parts = text3.split('.')
        flag = False
        if len(parts) == 4 and UrlReverser.is_ip_host(parts[0], parts[1], parts[2], parts[3]):
            flag = True

        sb = []
        sb.append(scheme)
        sb.append("://")
        if flag:
            sb.append(text3)
        else:
            for i in range(len(parts) - 1, -1, -1):
                if len(parts[i]) == 0:
                    return None
                if i != len(parts) - 1:
                    sb.append('.')
                sb.append(parts[i])
        if port is not None:
            sb.append(':')
            sb.append(port)
        if num3 != len(reversed_key):
            sb.append(reversed_key[num3:])
        return "".join(sb)

    @staticmethod
    def reverse_domain_host_back(reversed_key: str) -> str:
        if not reversed_key or len(reversed_key) < 6:
            return None
        if reversed_key[0] not in ('h', 's'):
            return None

        num = reversed_key.find('-')
        if num == -1 or num > 5:
            num = 6

        port = None
        if num > 1:
            port = reversed_key[1:num]

        num2 = 6
        if num2 >= len(reversed_key):
            return None

        num3 = reversed_key.find('/', num2)
        if num3 == -1:
            num3 = len(reversed_key)
        if num3 == num2:
            return None

        text2 = reversed_key[num2:num3 - 1] if (num3 - num2 - 1) > 0 else ""
        parts = text2.split('.')
        flag = False
        if len(parts) == 4 and UrlReverser.is_ip_host(parts[0], parts[1], parts[2], parts[3]):
            flag = True

        sb = []
        if flag:
            sb.append(text2)
        else:
            for i in range(len(parts) - 1, -1, -1):
                if len(parts[i]) == 0:
                    return None
                if i != len(parts) - 1:
                    sb.append('.')
                sb.append(parts[i])
        if num3 != len(reversed_key):
            sb.append(reversed_key[num3:])
        return "".join(sb)

    @staticmethod
    def is_ip_host(seg1: str, seg2: str, seg3: str, seg4: str) -> bool:
        try:
            v1 = int(seg1)
            v2 = int(seg2)
            v3 = int(seg3)
            v4 = int(seg4)
            # ushort in C# is 0 to 65535.
            return (0 <= v1 <= 65535 and 0 <= v2 <= 65535 and
                    0 <= v3 <= 65535 and 0 <= v4 <= 65535)
        except ValueError:
            return False

    def extract_domain_host_path(self, reversed_url: str):
        """
        Returns a tuple: (domain, host, l1_path)
        """
        if len(reversed_url) < 6:
            return (None, None, None)
        prefix = reversed_url[:6]
        rest = reversed_url[6:]
        idx = rest.find('/')
        domain = None
        if idx == -1:
            host = rest
            l1_path = None
        else:
            host = rest[:idx]
            # Split on both '/' and '?' using regex.
            arr = re.split(r'[/?]', rest[idx:])
            if len(arr) < 3:
                l1_path = None
            else:
                # Replicates: l1_path = reversedUrl.Substring(0, 6 + idx + 1 + len(arr[1]) + 1)
                l1_path = reversed_url[:6 + idx + 1 + len(arr[1]) + 1]
        array2 = [x for x in host.split('.') if x]
        if len(array2) == 4 and UrlReverser.is_ip_host(array2[0], array2[1], array2[2], array2[3]):
            domain = host
        elif len(array2) <= 2:
            domain = host
        else:
            flag = False
            # Try to match TLDs based on the loaded list.
            for num2 in range(min(self.max_tld_segs, len(array2) - 2), 0, -1):
                text3 = array2[0] + "."
                for i in range(1, num2 + 1):
                    text3 += array2[i] + "."
                if text3.lower() in self.tlds:
                    domain = f"{text3}{array2[num2 + 1]}."
                    flag = True
                    break
            if not flag:
                domain = f"{array2[0]}.{array2[1]}."
        host = prefix + host
        domain = prefix + domain
        return (domain, host, l1_path)

    def _extract_host_port_from_url(self, url: str):
        """
        Internal method to extract host, port, and the index of the end of the host segment.
        Returns a tuple: (host, port, host_end_idx) or (None, None, 0) on failure.
        """
        if not url:
            return (None, None, 0)
        idx = url.find("://")
        if idx == -1 or idx + len("://") == len(url):
            return (None, None, 0)
        scheme = url[:idx]
        if scheme != "http" and scheme != "https":
            return (None, None, 0)
        num2 = idx + len("://")
        host_end_idx = url.find('/', num2)
        if host_end_idx == num2:
            return (None, None, 0)
        if host_end_idx == -1:
            host_end_idx = len(url)
        text2 = url[num2:host_end_idx]
        parts = text2.split(':')
        if len(parts) == 0 or len(parts) > 2:
            return (None, None, 0)
        if len(parts) == 1:
            host = text2
            port = None
        else:
            if len(parts[1]) == 0 or len(parts[1]) > 5 or len(parts[0]) == 0:
                return (None, None, 0)
            host = parts[0]
            port = parts[1]
        return (host, port, host_end_idx)

    def extract_host_from_url(self, url: str):
        host, _, _ = self._extract_host_port_from_url(url)
        return host

    def extract_domain_host_path_from_url(self, url: str):
        """
        Returns a tuple: (domain, host, l1path)
        """
        domain = None
        host = None
        l1path = None
        host, port, host_end_idx = self._extract_host_port_from_url(url)
        if host is None:
            return (None, None, None)
        if host_end_idx != -1 and host_end_idx < len(url) - 1:
            arr = re.split(r'[/?]', url[host_end_idx + 1:])
            if len(arr) > 1:
                pos = host_end_idx + len(arr[0]) + 1
                if pos < len(url):
                    l1path = f"{host}/{arr[0]}{url[pos]}"
                else:
                    l1path = f"{host}/{arr[0]}"
        array2 = [x for x in host.split('.') if x]
        if len(array2) <= 2:
            domain = host
        elif len(array2) == 4 and UrlReverser.is_ip_host(array2[0], array2[1], array2[2], array2[3]):
            domain = host
        else:
            flag = False
            for num in range(min(self.max_tld_segs, len(array2) - 1), 0, -1):
                text = "." + array2[-1]
                for i in range(1, num):
                    text = f".{array2[len(array2) - 1 - i]}{text}"
                if UrlReverser.reverse_tld(text) in self.tlds:
                    flag = True
                    domain = f"{array2[len(array2) - num - 1]}{text}"
                    break
            if not flag:
                domain = f"{array2[-2]}.{array2[-1]}"
        return (domain, host, l1path)

    @staticmethod
    def reverse_tld(tld: str) -> str:
        if not tld:
            return tld
        parts = [p for p in tld.split('.') if p]
        sb = []
        for num in range(len(parts) - 1, -1, -1):
            sb.append(parts[num] + ".")
        return "".join(sb)

    def extract_segmented_reversed_url(self, reversed_key: str, reversed_flag: bool):
        """
        Returns an instance of SegmentedReversedUrl if extraction succeeds; otherwise, returns None.
        """
        result = None
        if not reversed_flag:
            reversed_key = UrlReverser.reverse(reversed_key)
        if not reversed_key:
            return result
        if len(reversed_key) < 6:
            return result
        if reversed_key[0] not in ('h', 's'):
            return result

        num = reversed_key.find('-')
        if num == -1 or num > 5:
            num = 6

        # Extract port if present
        port = None
        if num > 1:
            port = reversed_key[1:num]

        num2 = 6
        if num2 >= len(reversed_key):
            return result

        num3 = reversed_key.find('/', num2)
        if num3 == -1:
            num3 = len(reversed_key)
        if num3 == num2:
            return result

        text2 = reversed_key[num2:num3]
        parts = [p for p in text2.split('.') if p]
        flag = False
        if len(parts) == 4 and UrlReverser.is_ip_host(parts[0], parts[1], parts[2], parts[3]):
            flag = True

        i = num2
        if flag or len(parts) <= 2:
            i = num3
        else:
            flag2 = False
            while i < num3:
                if reversed_key[i] == '.':
                    key_part = reversed_key[num2:i+1]
                    if key_part in self.tlds:
                        flag2 = True
                    elif flag2:
                        i += 1
                        break
                i += 1
            if not flag2:
                i = num2 + len(parts[0]) + 1 + len(parts[1]) + 1

        num4 = -1
        num5 = -1
        num6 = len(reversed_key)
        if num3 == len(reversed_key):
            num4 = 0
            num5 = 0
            num6 = 0
        else:
            num5 = num3
            num4 = -1
            for j in range(num5 + 1, len(reversed_key)):
                if reversed_key[j] in self.l1_path_delimiters:
                    num4 = j
                    break
            if num4 == -1:
                num4 = num5
            num4 += 1

        reversed_domain = reversed_key[:i]
        reversed_host_suffix = reversed_key[i:num3]
        l1_path_suffix = reversed_key[num5:num4]
        url_suffix = reversed_key[num4:num6]

        result = SegmentedReversedUrl(reversed_domain, reversed_host_suffix, l1_path_suffix, url_suffix)
        return result


# Example usage:
if __name__ == "__main__":
    # Suppose we have a TLD file named "tld.txt" in the current directory.
    # For testing, create a simple file with a few TLDs (each on its own line).
    reverser = UrlReverser("tld.txt")
    
    # Example URL to reverse
    url = "http://www.example.com/path"
    reversed_url = UrlReverser.reverse(url)
    print("Reversed URL:", reversed_url)
    
    # Convert back
    if reversed_url:
        original_url = UrlReverser.reverse_back(reversed_url)
        print("Reversed back:", original_url)
