# selection_features.py

import math
#from url_processor import UrlReverser, URLFeatures
from UrlReverser import UrlReverser, SegmentedReversedUrl
from UrlFeatures import URLFeatures, Fields
import numpy as np
from enum import IntEnum

# Create a global classifier instance
#urlml.initialize_models()

class FeatureNameWithHighCoverage(IntEnum):
    AgeLimit = 0
    AgeLimit_NUM = 1
    BuilderMode_NUM = 2
    CategoryFeatures_NUM = 3
    Category_NUM = 4
    CodePage = 5
    CodePage_NUM = 6
    Country_NUM = 7
    CrawlPriority = 8
    CrawlPriority_NUM = 9
    DUODP_NUM = 10
    DUPipeline_AdDetectedTotal_NUM = 11
    DUPipeline_AdDetected_NUM = 12
    DUPipeline_AltEntityId_NUM = 13
    DUPipeline_CJKAdult_v1_NUM = 14
    DUPipeline_CQAggregateModelScore_NUM = 15
    DUPipeline_CommonSerp_NUM = 16
    DUPipeline_ConvertedDocumentCrc32_NUM = 17
    DUPipeline_CopyRightEndDate_NUM = 18
    DUPipeline_CrossDomainOutlinks_NUM = 19
    DUPipeline_DcFeatures_NUM = 20
    DUPipeline_DocumentLocation_V1_NUM = 21
    DUPipeline_EmptySERPSodium_NUM = 22
    DUPipeline_EmptySerpJunk_v1_NUM = 23
    DUPipeline_EntityId_NUM = 24
    DUPipeline_FileExtension_NUM = 25
    DUPipeline_GDIJunk_v1_NUM = 26
    DUPipeline_GDISpam_v1_NUM = 27
    DUPipeline_HtmlMarkupSchemaOrg_v1_NUM = 28
    DUPipeline_InlinkSpamPage_NUM = 29
    DUPipeline_JAAdult_v1_NUM = 30
    DUPipeline_JASoft404_v1_NUM = 31     
    DUPipeline_JunkPage_v3_NUM = 32
    DUPipeline_KeywordStuffingSpam_v2_NUM = 33
    DUPipeline_MobileUrls_NUM = 34
    DUPipeline_MultiInstanceUrlInputV2_NUM = 35
    DUPipeline_MultiInstanceUrlPhraseV2_NUM = 36
    DUPipeline_NOCDG_MGCOutput_NUM = 37
    DUPipeline_OdpClassifier_Content_v2_NUM = 38
    DUPipeline_OpenGraphOutput_V2_NUM = 39
    DUPipeline_ParkedDomain_v1_NUM = 40
    DUPipeline_ProfileSpam_v1_NUM = 41
    DUPipeline_ROWAdult_LA_V1_NUM = 42
    DUPipeline_RedirectSpam_v1_NUM = 43
    DUPipeline_RelevantEntityNames_NUM = 44
    DUPipeline_RepresentativeImagesIEv1_NUM = 45
    DUPipeline_ResponsiveDesignSpans_NUM = 46
    DUPipeline_SERP_v1_NUM = 47
    DUPipeline_ScriptsCombinedShingle_NUM = 48
    DUPipeline_Soft404Neon_NUM = 49
    DUPipeline_Soft404_v1_NUM = 50
    DUPipeline_SpamPage_v4_NUM = 51
    DUPipeline_SpamPage_v5_NUM = 52
    DUPipeline_TranslatedTitleInputV1_NUM = 53
    DUPipeline_TranslatedTitleOutputV2_NUM = 54
    DUPipeline_WrapStarFactsV1_NUM = 55
    DUPipeline_WrapStar_DU_v1_NUM = 56
    DUPipeline_WrapStar_Reduced_v1_NUM = 57
    DUV2_CPDErrors = 58
    DUV2_CPDErrors_NUM = 59
    DUV2_CPDScr_v3 = 60
    DUV2_CPDScr_v3_NUM = 61
    DUV2_CPDScr_v4 = 62
    DUV2_CPDScr_v4_NUM = 63
    DUV2_CPD_v3_NUM = 64
    DUV2_CPD_v4_NUM = 65
    DUV2_LUDScr_v1 = 66
    DUV2_LUDScr_v1_NUM = 67
    DUV2_LUD_v1_NUM = 68
    DUV2_Lang_NUM = 69
    DUV2_LastShingleprint_NUM = 70
    DUV2_LastTriggerTime_NUM = 71
    DUV2_NerExtraction_v2_NUM = 72
    DUV2_TwitterSummaryCard_v1_NUM = 73
    DUV2_VDOMBody_v2_NUM = 74
    DUV2_VisualDateScr_v1 = 75
    DUV2_VisualDateScr_v1_NUM = 76
    DUV2_VisualDate_v1_NUM = 77
    DUV2_VisualHeadersV3_NUM = 78
    DUV2_VisualTime_NUM = 79
    DUV2_WordBrokenUrl_NUM = 80
    DUV2_req_NUM = 81
    DiscoveryDate = 82
    DiscoveryDate_NUM = 83
    DisplayAspectRatio = 84
    DisplayXDim = 85
    DisplayYDim = 86
    HeadersCount = 87
    IframeExternalCount = 88
    IframeExternalCount_NUM = 89
    ImageHostDepth = 90
    ImageHostLength = 91
    ImagePathDepth = 92
    ImageUrlLength = 93
    InLinkShingle_NUM = 94
    InjHdr_CDG_6_NUM = 95
    InjHdr_CDG_8_NUM = 96
    InjHdr_CDG_AdditionalTitleSources_NUM = 97
    InjHdr_CDG_E_NUM = 98
    InjHdr_CDG_H_NUM = 99
    InjHdr_CrispBig_Images_NUM = 100
    InjHdr_CrispBig_Timestamp_NUM = 101
    InjHdr_DD_v1_NUM = 102
    InjHdr_DUSerpImpr_v1_NUM = 103
    InjHdr_FS_16_FS = 104
    InjHdr_FS_16_FS_NUM = 105
    InjHdr_MobileOkX_v1 = 106
    InjHdr_MobileOkX_v1_NUM = 107
    InlinkSpamPageConfidence_NUM = 108
    JunkPageConfidenceV3_NUM = 109
    Language_NUM = 110
    LastLargeShinglePrint_NUM = 111
    LayoutShingle4SJRE_NUM = 112
    MultiInstanceUrlPhrase_NUM = 113
    NOCDG_DUPipeline_AdultDownloadScore_NUM = 114
    NOCDG_DUPipeline_AdultEscortScore_NUM = 115
    NOCDG_DUPipeline_DCMainBody_NUM = 116
    NOCDG_DUPipeline_HiddenNodeList_NUM = 117
    NOCDG_DUPipeline_IsDCArticle_NUM = 118
    NOCDG_DUPipeline_IsDCNewsOrArticle_NUM = 119
    NOCDG_DUPipeline_MiTitleHash_v1_NUM = 120
    NOCDG_DUPipeline_PersonNames_v1_NUM = 121
    NOCDG_DUPipeline_PlaceNames_v1_NUM = 122
    NOCDG_DUPipeline_RTMetaKeywords_NUM = 123
    NOCDG_DUV2_AnnoyingAds = 124
    NOCDG_DUV2_AnnoyingAds_NUM = 125
    NOCDG_DUV2_ByLineCPD_NUM = 126
    NOCDG_DUV2_CBSScore = 127
    NOCDG_DUV2_CBSScore_NUM = 128
    NOCDG_DUV2_CBSSize = 129
    NOCDG_DUV2_CBSSize_NUM = 130
    NOCDG_DUV2_CBSVersion = 131
    NOCDG_DUV2_CBSVersion_NUM = 132
    NOCDG_DUV2_CPDOriginalJsonLDDateUtc_NUM = 133
    NOCDG_DUV2_CPD_EnvelopeHeaderKeys_NUM = 134
    NOCDG_DUV2_CQAnnoyingAdsV2 = 135
    NOCDG_DUV2_CQAnnoyingAdsV2_NUM = 136
    NOCDG_DUV2_ContentStream_NUM = 137
    NOCDG_DUV2_DebugDcJsonBlob1 = 138
    NOCDG_DUV2_DebugDcJsonBlob1_NUM = 139
    NOCDG_DUV2_DebugNoDcDoc_NUM = 140
    NOCDG_DUV2_DebugSemanticVDom_NUM = 141
    NOCDG_DUV2_DocLocValues_NUM = 142
    NOCDG_DUV2_HighAuthority = 143
    NOCDG_DUV2_HighAuthority_NUM = 144
    NOCDG_DUV2_HighQuality = 145
    NOCDG_DUV2_HighQualityV3 = 146
    NOCDG_DUV2_HighQualityV3_NUM = 147
    NOCDG_DUV2_HighQuality_NUM = 148
    NOCDG_DUV2_KrakenV3Score_NUM = 149
    NOCDG_DUV2_LUDOriginalJsonLDDateUtc_NUM = 150
    NOCDG_DUV2_MGC_NUM = 151
    NOCDG_DUV2_MostFrequentWords10_NUM = 152
    NOCDG_DUV2_OBTriage_NUM = 153
    NOCDG_DUV2_VPC_IsVideo_NUM = 154
    NOCDG_DUV2_adultProductDUv2_NUM = 155
    NOCDG_DUV2_emptySerp_NUM = 156
    NOCDG_DUV2_keywordStuffing_NUM = 157
    NOCDG_SF_SourceVersion_NUM = 158
    NOCDG_SJRERuleIDHistory = 159
    NOCDG_SJRERuleIDHistory_NUM = 160
    NOCDG_UrlLastPhrase_NUM = 161
    PageHostLength = 162
    PageIsDefaultPort = 163
    PageIsDefaultProtocol = 164
    PageIsDomainHomePage = 165
    PageIsHostHomePage = 166
    PageIsIPHost = 167
    PageNumGenericSegs = 168
    PagePathDepth = 169
    PageUrlLength = 170
    SFSDownloadDuration = 171
    SFSDownloadDuration_NUM = 172
    SFSDownloadTimestamp_NUM = 173
    SFSStatus_NUM = 174
    SFSTaskId_NUM = 175
    SFSUrlId = 176
    SFSUrlId_NUM = 177
    SF_Lifetime = 178
    SF_Lifetime_NUM = 179
    SF_PreferenceScale_NUM = 180
    SF_PublishDate_NUM = 181
    SF_Source_NUM = 182
    Scraping_NUM = 183
    ScriptEmbeddedCount = 184
    ScriptEmbeddedCount_NUM = 185
    ScriptExternalCount = 186
    ScriptExternalCount_NUM = 187
    ScriptInternalCount = 188
    ScriptInternalCount_NUM = 189
    Shingleprint_NUM = 190
    Simhash_NUM = 191
    SnippetRobotsMaxImagePreview = 192
    SnippetRobotsMaxImagePreview_NUM = 193
    SnippetRobotsMaxSnippet_NUM = 194
    SnippetRobotsMaxVideoPreview_NUM = 195
    SpamJunkRuleID = 196
    SpamJunkRuleID_NUM = 197
    SpamPageConfidenceV4_NUM = 198
    SpamPageConfidenceV5_NUM = 199
    StaticRank1_16 = 200
    StaticRank1_16_NUM = 201
    StaticRank2_16 = 202
    StaticRank2_16_NUM = 203
    StaticRank3_16_NUM = 204
    TbDomainHits = 205
    TbDomainHits_NUM = 206
    TbDomainUsers = 207
    TbDomainUsers_NUM = 208
    TbUrlHits_NUM = 209
    TbUrlUsers_NUM = 210
    Truncation_NUM = 211
    UrlMLScore = 212
    VisualTitle_NUM = 213

    @classmethod
    def from_string(cls, name: str) -> int:
        """Return the integer value of the feature name, or -1 if not found."""
        try:
            return cls[name].value
        except KeyError:
            return -1

    @classmethod
    def count(cls) -> int:
        """Return the count of enum members as an integer."""
        return len(cls)
# FeatureNameWithHighCoverage is a list of feature names that are expected to have high coverage.

featureNumber = len(FeatureNameWithHighCoverage)

HeadersToLog = set([
    "Domain-Rank16",
    "StaticRank1_16",
    "StaticRank2_16",
    "StaticRank3_16",
    "IP-Address",
    "IP-Addresses-Returned",
    "Redirected-To-IP-Address",
    "Media-DU-EmbedUrl",
    "Media-DU-VideoDescription",
    "Media-DU-VideoPubDate",
    "Media-DU-VideoTags",
    "Media-DU-VideoTitle",
    "Media-DU-VideoViewCount",
    "Last-DownLoad-Http-Code",
    "Last-Crawler-Time",
    "Last-Download-Time",
    "Download-Time",
    "Download-LowDate-Time",
    "News-Source-PingFrequency",
    "MsnBot-Content-Status-Type",
    "Original-HTTP-Response-Status",
    "Redirected-To-URL",
    "SFSDownloadTimestamp",
    "Download-Status",
    "Document-Length",
    "Document-URL",
    "Found-Date",
    "Found-Time",
    "Found-Seconds",
    "Title",
    "NormalizedTitle",
    "DUV2_NewsOGTitle",
    "DUV2_NewsOGDescription",
    "Description",
    "DUPipeline_WebDominantImage",
    "DUPipeline_RTDominantImage",
    "DUPipeline_RepresentativeImagesIEv1",
    "DUPipeline_PublicationDate_v2",
    "DUPipeline_OpenGraphOutput_V2",
    "News-Article-Headline",
    "News-Article-Description"
])

# Dummy set for header feature names.
featureNameSet = set([name for name in FeatureNameWithHighCoverage.__members__])

# from index to name mapping
def feature_name_from_int(index: int) -> str:
    try:
        return FeatureNameWithHighCoverage(index).name
    except ValueError:
        return "UnknownFeature"

def feature_convert_to_int(ftr: str) -> int:
    
    LENGTH_THRESHOLD = 15
    if not ftr or len(ftr) > LENGTH_THRESHOLD or not ftr[0].isdigit():
        return 0

    try:
        r = float(ftr)
    except ValueError:
        return 0

    if r < 0:
        return 0

    result = math.floor(r * 1000)

    if result > 2147483647 or result < -2147483648:    # int.MaxValue in C#  2,147,483,647 and int.MinValue  -2,147,483,648 
        return 0
     # raise OverflowError('number is not within C# int range')                                           
    else:
        return int(result)

    #return int(math.floor(r * 1000))



# Dummy variable for SF_Source bypass check.
by_pass_sf_source = "bypass.example.com"

def get_selection_features(sUrl: str, headers: dict, urlmlscore):
    """
    Compute a feature vector and bypass flag given a URL (sUrl) and its headers.
    Returns a tuple: (feature_vector, by_pass_page_selection)
    """
    # BLOCK 1: Initialize feature vector and by_pass_page_selection flag.
    # when dtype is np.int32, 100% parity from C# in Scope but model want np.float32
    feature_vector = np.zeros(featureNumber, dtype=np.float32) 
    by_pass_page_selection = False
    try: 
        # BLOCK 2: Compute URL ML score.
        #urlml_score = urlml.process_single_uri(sUrl)

        # (Metric hits commented out)
        idx = FeatureNameWithHighCoverage.UrlMLScore
        feature_vector[idx] = round(urlmlscore, 2) * 100

        # BLOCK 4: Set PageUrlLength and extract URL features.
        idx = FeatureNameWithHighCoverage.PageUrlLength
        # feature_vector[idx] = len(sUrl) due to special character - same reason with image url below
        feature_vector[idx] = len(sUrl.encode('utf-16-le')) // 2

        url_reverser = UrlReverser()
        segmented_reversed_url = url_reverser.extract_segmented_reversed_url(sUrl, False)
    # url_features = URLFeatures.from_segmented_rurl(segmented_reversed_url)
        url_features = URLFeatures.get_url_features_v2(segmented_reversed_url.ReversedHostSuffix, segmented_reversed_url.ReversedDomain, segmented_reversed_url.L1PathSuffix, segmented_reversed_url.UrlSuffix)
    
        #intermediateResults['urlFeatures'] = str(url_features)

        idx = FeatureNameWithHighCoverage.PageIsDomainHomePage
        feature_vector[idx] = 1 if url_features.IsDomainHomePage else 0

        # BLOCK 6: Set PageNumGenericSegs and HeadersCount.
        idx = FeatureNameWithHighCoverage.PageNumGenericSegs
        feature_vector[idx] = url_features.NumGenericSegs
        idx = FeatureNameWithHighCoverage.HeadersCount
        feature_vector[idx] = len(headers)

        # BLOCK 7: Extract og:image URL from headers and update header features.
        og_img_url = ""
        for h in HeadersToLog:
            if h in headers and len(headers[h]) > 0:
                for s in headers[h]:
                    parts = s.split('og:image","Value":["')
                    if len(parts) > 1:
                        og_img_url = parts[1].split('"]},')[0]
    #                    print(f"Extracted og:image URL: {og_img_url}")
                        break

        # Process header fields for additional features.
        for h, h_value in headers.items():
            if h in featureNameSet:
                idx = FeatureNameWithHighCoverage[h]
                feature_vector[idx] = feature_convert_to_int(h_value[0])
            h_key_num = h + "_NUM"
            if h_key_num in featureNameSet:
                idx = FeatureNameWithHighCoverage[h_key_num]
                feature_vector[idx] = len(h_value)

        # BLOCK 8: Set PagePathDepth, PageIsDefaultPort, and capture web dominant image.
        idx = FeatureNameWithHighCoverage.PagePathDepth
        feature_vector[idx] =  url_features.PathDepth 
        idx = FeatureNameWithHighCoverage.PageIsDefaultPort
        feature_vector[idx] = 1 if url_features.IsDefaultPort else 0
        web_dom_image = ""
        if "DUPipeline_WebDominantImage" in headers and len(headers["DUPipeline_WebDominantImage"]) > 0:
            for s in headers["DUPipeline_WebDominantImage"]:
                if len(s) > len(web_dom_image):
                    web_dom_image = s
        idx = FeatureNameWithHighCoverage.PageHostLength
        feature_vector[idx] = url_features.HostLength

        # BLOCK 9: Extract RTDominantImage.
        rt_dom_image = ""
        if "DUPipeline_RTDominantImage" in headers and len(headers["DUPipeline_RTDominantImage"]) > 0:
            for s in headers["DUPipeline_RTDominantImage"]:
                if len(s) > len(rt_dom_image):
                    rt_dom_image = s

        # BLOCK 10: Set PageIsHostHomePage and process image URL features.
        idx = FeatureNameWithHighCoverage.PageIsHostHomePage
        feature_vector[idx] = 1 if url_features.IsHostHomePage else 0
        image_url = og_img_url
        if len(web_dom_image) > len(image_url):
            image_url = web_dom_image
        if len(rt_dom_image) > len(image_url):
            image_url = rt_dom_image
        idx = FeatureNameWithHighCoverage.PageIsIPHost
        feature_vector[idx] = 1 if url_features.IsIPHost else 0

        if len(image_url) > 0:
            try:
                
                
                segmented_reversed_url_image = url_reverser.extract_segmented_reversed_url(image_url, False)
                url_features_image = URLFeatures.get_url_features_v2(segmented_reversed_url_image.ReversedHostSuffix, segmented_reversed_url_image.ReversedDomain, segmented_reversed_url_image.L1PathSuffix, segmented_reversed_url_image.UrlSuffix)

                # feature_vector[idx] = len(image_url)
                # disaprity betwwen C# and Python Length
                # https://www.kaashivinfotech.com/blog/wp-content/uploads/2025/06/Who-Is-Alan-Turing-7-Mind-Blowing-Facts-About-the-Man-Who-Invented-Modern-Computing-🧠.png 
                # Python's len returns 153 while C#'s Len returns 154 due to special character '🧠'

                idx = FeatureNameWithHighCoverage.ImageUrlLength
                feature_vector[idx] =  len(image_url.encode('utf-16-le')) // 2
                idx = FeatureNameWithHighCoverage.ImageHostLength
                feature_vector[idx] = url_features_image.HostLength
                idx = FeatureNameWithHighCoverage.ImagePathDepth
                feature_vector[idx] = url_features_image.PathDepth
                idx = FeatureNameWithHighCoverage.ImageHostDepth
                feature_vector[idx] = url_features_image.HostDepth 
            except Exception:
                idx = FeatureNameWithHighCoverage.ImageUrlLength
                feature_vector[idx] = 1
                idx = FeatureNameWithHighCoverage.ImageHostLength
                feature_vector[idx] = 0
                idx = FeatureNameWithHighCoverage.ImagePathDepth
                feature_vector[idx] = 0
                idx = FeatureNameWithHighCoverage.ImageHostDepth
                feature_vector[idx] = 0

        # BLOCK 11: Compute display dimensions and aspect ratio.
        ydim = 0
        if "Media-DisplayYDim" in headers and len(headers["Media-DisplayYDim"]) > 0:
            for s in headers["Media-DisplayYDim"]:
                try:
                    dim = int(s)
                    if dim > ydim:
                        ydim = dim
                except:
                    pass
        idx = FeatureNameWithHighCoverage.PageIsDefaultProtocol
        feature_vector[idx] = 1 if url_features.IsDefaultProtocol else 0
        xdim = 0
        if "Media-DisplayXDim" in headers and len(headers["Media-DisplayXDim"]) > 0:
            for s in headers["Media-DisplayXDim"]:
                try:
                    dim = int(s)
                    if dim > xdim:
                        xdim = dim
                except:
                    pass
        ar = xdim // ydim if ydim > 0 else 0
        idx = FeatureNameWithHighCoverage.DisplayYDim
        feature_vector[idx] = ydim
        idx = FeatureNameWithHighCoverage.DisplayXDim
        feature_vector[idx] = xdim
        idx = FeatureNameWithHighCoverage.DisplayAspectRatio
        feature_vector[idx] = ar

        # BLOCK 12: Process SF_Source header to determine bypass.
        if "SF_Source" in headers and len(headers["SF_Source"]) > 0:
            for s in headers["SF_Source"]:
                try:
                    result_uri = urlparse(s)
                    if result_uri.hostname == by_pass_sf_source:
                        by_pass_page_selection = True
                        break
                except Exception:
                    continue
                if by_pass_page_selection:
                    break
                
    except Exception as e:
        pass

    return (feature_vector, by_pass_page_selection)

# For testing purposes, you can define a main function.
if __name__ == "__main__":
    # Dummy header dictionary for testing.
    dummy_headers = {
        "DUPipeline_WebDominantImage": ["{\"og:image\",\"Value\":[\"http://www.example.com/image.jpg\"]},extra"],
        "DUPipeline_RTDominantImage": ["http://www.example.com/rtimage.jpg"],
        "Media-DisplayYDim": ["720"],
        "Media-DisplayXDim": ["1280"],
        "SF_Source": ["http://bypass.example.com/source"]
    }
    test_url = "http://www.example.com/path/to/resource?query=param"
    features, bypass = get_selection_features(test_url, dummy_headers)
    print("Feature vector:")
    print(features)
    print("Bypass page selection:", bypass)
